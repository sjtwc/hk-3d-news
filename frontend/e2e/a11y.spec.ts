import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test("district list has no critical accessibility violations", async ({ page }) => {
  await page.goto("/list");
  const results = await new AxeBuilder({ page }).analyze();
  const serious = results.violations.filter(
    (violation) => violation.impact === "critical" || violation.impact === "serious",
  );
  expect(serious).toEqual([]);
});
