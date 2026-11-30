import { expect, test } from "@playwright/test";

test("submits by keyboard and restores a labeled simulated answer", async ({ page }) => {
  const origin = "http://127.0.0.1:3117";
  const conversation = { id: "browser-fixture", title: "Mock check" };
  const user = { id: "u1", role: "user", content: "Reset password", citations: [] };
  const mockAnswer = {
    id: "a1", role: "assistant", content: "Use the verified reset portal.",
    grounding_status: "references", provider_status: "disabled",
    generation_mode: "mock", generation_outcome: "succeeded",
    citations: [{ id: "cite_fixture", label: "Reset guide", version_sequence: 1 }],
  };
  let submitted = false;
  await page.route("**/api/v1/**", async route => {
    const request = route.request();
    const path = new URL(request.url()).pathname;
    const headers = {
      "Access-Control-Allow-Origin": origin,
      "Access-Control-Allow-Credentials": "true",
      "Access-Control-Allow-Headers": "content-type,x-csrftoken",
      "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
    };
    if (request.method() === "OPTIONS") return route.fulfill({ status: 204, headers });
    if (path.endsWith("/messages")) {
      expect(request.postDataJSON()).toEqual({ question: "Reset password" });
      submitted = true;
      return route.fulfill({
        status: 201, headers,
        json: { conversation, user_message: user, assistant_message: mockAnswer },
      });
    }
    const json = path.endsWith("/auth/me") ? { user: { id: 1 } }
      : path.endsWith("/auth/csrf") ? { csrfToken: "fixture" }
      : path.endsWith("/conversations") ? { conversations: [conversation] }
      : { conversation, messages: submitted ? [user, mockAnswer] : [] };
    return route.fulfill({ headers, json });
  });

  await page.goto(origin + "/copilot");
  const composer = page.getByRole("textbox", { name: "Question" });
  await expect(composer).toBeEnabled();
  await composer.fill("Reset password");
  await composer.press("Enter");
  const answer = page.getByRole("article", { name: "Simulated answer" });
  await expect(answer).toContainText("Use the verified reset portal.");
  await expect(answer.getByRole("list", { name: "Authorized references" })).toContainText("Reset guide");
  await expect(composer).toBeFocused();
  const contrast = await answer.evaluate(element => {
    const style = getComputedStyle(element);
    const luminance = (color: string) => {
      const channels = color.match(/[\d.]+/g)?.slice(0, 3).map(value => Number(value) / 255) ?? [];
      const [red, green, blue] = channels.map(value => value <= 0.04045
        ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4);
      return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
    };
    const values = [luminance(style.color), luminance(style.backgroundColor)].sort((a, b) => b - a);
    return (values[0] + 0.05) / (values[1] + 0.05);
  });
  expect(contrast).toBeGreaterThanOrEqual(4.5);
  await page.reload();
  await expect(answer).toBeVisible();
});
