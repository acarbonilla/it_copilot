import { expect, test } from "@playwright/test";

const origin = process.env.M2_BROWSER_ORIGIN;
const email = process.env.M2_BROWSER_EMAIL;
const password = process.env.M2_BROWSER_PASSWORD;

test("manages a private reference through the live authenticated API", async ({ page }) => {
  test.skip(!origin || !email || !password, "Requires the isolated M2 browser environment");
  test.setTimeout(60_000);
  const external: string[] = [];
  await page.route("https://docs.acme.com/**", route => {
    external.push(route.request().url());
    return route.abort();
  });
  await page.goto(`${origin}/login`);
  await page.getByLabel("Email address").fill(email!);
  await page.getByLabel("Password").fill(password!);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.waitForURL("**/dashboard");
  await page.getByRole("link", { name: "Open Private Web Documentation", exact: true }).click();
  const add = page.getByRole("button", { name: "Add reference" });
  await add.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByLabel("Title")).toBeFocused();
  const title = `Browser reference ${Date.now()}`;
  await page.getByLabel("Title").fill(title);
  await page.getByLabel("HTTPS URL").fill("https://docs.acme.com:443/path?x=2&x=1#fragment");
  await page.getByLabel("Notes").fill("<b>Inert note</b>");
  await page.getByRole("button", { name: "Save reference" }).click();
  await page.getByRole("button", { name: title }).click();
  await expect(page.getByLabel("HTTPS URL")).toHaveValue("https://docs.acme.com/path?x=2&x=1");
  await expect(page.getByLabel("Notes")).toHaveValue("<b>Inert note</b>");
  await page.getByLabel("Title").fill(`${title} updated`);
  await page.getByRole("button", { name: "Save reference" }).click();
  await page.getByRole("button", { name: `${title} updated` }).click();
  await page.getByRole("button", { name: "Delete reference", exact: true }).click();
  await page.getByRole("button", { name: "Confirm deletion" }).click();
  await expect(page.getByRole("button", { name: `${title} updated` })).toHaveCount(0);
  await expect(add).toBeFocused();
  expect(external).toEqual([]);
});
