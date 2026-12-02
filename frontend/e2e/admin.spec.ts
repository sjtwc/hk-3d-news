import { expect, test } from "@playwright/test";

test("admin requires a token before showing sources", async ({ page }) => {
  await page.goto("/admin");
  await expect(page.getByLabel(/admin token/i)).toBeVisible();
  await expect(page.getByRole("button", { name: /sign in/i })).toBeVisible();
});
