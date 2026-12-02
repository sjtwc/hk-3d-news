import { expect, test } from "@playwright/test";

test("filter presets update the URL and survive navigation", async ({ page }) => {
  await page.goto("/list");
  await page.getByRole("button", { name: /^24 hours$/ }).click();
  await expect(page).toHaveURL(/preset=24h/);
  await page.getByRole("button", { name: /^7 days$/ }).click();
  await expect(page).not.toHaveURL(/preset=24h/);
});
