import { chromium } from 'playwright';
import assert from 'node:assert/strict';

const browser = await chromium.launch({
  headless: true,
  args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']
});
const page = await browser.newPage({ viewport: { width: 1365, height: 950 }, deviceScaleFactor: 1 });
const pageErrors = [];
page.on('pageerror', error => pageErrors.push(error.message));

try {
  await page.goto('http://127.0.0.1:4173/prototypes/bodi-3d-character-lab.html', { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForFunction(() => {
    const status = document.querySelector('#engine-status')?.textContent || '';
    return status.includes('Ready') || status.includes('unavailable');
  }, { timeout: 45000 });
  const status = await page.locator('#engine-status').textContent();
  assert.match(status, /Ready/, 'Three.js renderer should initialize');
  await page.locator('#stage canvas').waitFor({ state: 'visible', timeout: 10000 });

  for (const state of ['walk', 'run', 'jump', 'idle']) {
    const button = page.locator(`[data-state="${state}"]`);
    await button.click();
    await assert.equal(await button.getAttribute('aria-pressed'), 'true');
  }

  await page.locator('#auto-rotate').check();
  await page.locator('#reduced-motion').check();
  await assert.equal(await page.locator('[data-state="idle"]').getAttribute('aria-pressed'), 'true');
  await page.locator('#reset-camera').click();

  const canvasLabel = await page.locator('#stage canvas').getAttribute('aria-label');
  assert.match(canvasLabel || '', /three-dimensional model of Bodi/i, 'Canvas should have an accessible description');
  await page.screenshot({ path: 'bodi-3d-preview-desktop.png', fullPage: true });

  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(250);
  const mobileLayout = await page.evaluate(() => ({
    viewport: window.innerWidth,
    document: document.documentElement.scrollWidth,
    canvasWidth: document.querySelector('#stage canvas')?.getBoundingClientRect().width || 0,
    controlsVisible: [...document.querySelectorAll('[data-state]')].every(button => button.getBoundingClientRect().width > 0)
  }));
  assert.ok(mobileLayout.document <= mobileLayout.viewport, 'Mobile preview should not overflow horizontally');
  assert.ok(mobileLayout.canvasWidth > 0, '3D canvas should remain visible on mobile');
  assert.equal(mobileLayout.controlsVisible, true, 'All motion controls should remain visible on mobile');
  await page.locator('[data-state="walk"]').click();
  await assert.equal(await page.locator('[data-state="walk"]').getAttribute('aria-pressed'), 'true');
  await page.screenshot({ path: 'bodi-3d-preview-mobile.png', fullPage: true });

  assert.deepEqual(pageErrors, [], 'Page should not emit uncaught JavaScript errors');
  console.log('PASS: WebGL renderer, motion states, reduced motion, camera reset, accessible canvas label, desktop/mobile layout and no uncaught page errors.');
} finally {
  await browser.close();
}
