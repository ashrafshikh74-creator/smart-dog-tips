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

  await page.screenshot({ path: 'bodi-3d-preview.png', fullPage: true });
  assert.deepEqual(pageErrors, [], 'Page should not emit uncaught JavaScript errors');
  console.log('PASS: WebGL renderer, canvas, motion controls, reduced motion, camera reset and no uncaught page errors.');
} finally {
  await browser.close();
}
