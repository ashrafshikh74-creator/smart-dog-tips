const { test, expect } = require("@playwright/test");
const AxeBuilder = require("@axe-core/playwright").default;

const publicPages = [
  "/",
  "/about.html",
  "/affiliate-disclosure.html",
  "/age-calculator.html",
  "/care.html",
  "/cat-enrichment.html",
  "/cats.html",
  "/contact.html",
  "/disclaimer.html",
  "/dog-training.html",
  "/dogs.html",
  "/nutrition.html",
  "/pawtint-id.html",
  "/pet-home.html",
  "/play.html",
  "/privacy.html",
  "/products.html",
  "/world.html"
];

test.describe("PawTint public pages", () => {
  for (const path of publicPages) {
    test(`loads ${path} with a page title and one main heading`, async ({ page }) => {
      const response = await page.goto(path);
      expect(response, `No document response for ${path}`).not.toBeNull();
      expect(response.status(), `Unexpected HTTP status for ${path}`).toBe(200);
      await expect(page).toHaveTitle(/\S/);
      await expect(page.locator("h1")).toHaveCount(1);
    });
  }
});

test.describe("PawTint accessibility baseline", () => {
  for (const path of publicPages) {
    test(`axe-core scan: ${path}`, async ({ page }, testInfo) => {
      await page.goto(path);
      const results = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
        .analyze();

      await testInfo.attach("axe-accessibility-report.json", {
        body: JSON.stringify({
          page: path,
          violationCount: results.violations.length,
          violations: results.violations
        }, null, 2),
        contentType: "application/json"
      });

      const blockers = results.violations.filter(
        (violation) => ["critical", "serious"].includes(violation.impact)
      );
      expect(
        blockers.map((item) => ({
          id: item.id,
          impact: item.impact,
          description: item.description,
          affectedNodes: item.nodes.length
        })),
        `Critical/serious accessibility issues on ${path}; see attached axe report`
      ).toEqual([]);
    });
  }
});
