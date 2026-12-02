import { expect, test } from "@playwright/test";

test("map shell renders and switches to the accessible list", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: /HK 3D News Map/i })).toBeVisible();
  await page.getByRole("link", { name: /district list/i }).click();
  await expect(page).toHaveURL(/\/list/);
  await expect(page.getByRole("table")).toBeVisible();
});
