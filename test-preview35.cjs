// Serve only the candidate archive through an intercepted origin.
// Exercise an SPA fallback and raw .gz assets without Content-Encoding.
const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { execFileSync } = require("node:child_process");
const archive = "artifacts/Lafz-Web-M35.zip";
const files = new Set(
  execFileSync("unzip", ["-Z1", archive], { encoding: "utf8" })
    .trim()
    .split("\n"),
);
(async () => {
  const b = await chromium.launch({ channel: "chromium", headless: true });
  try {
    const p = await b.newPage();
    const errors = [];
    const requests = [];
    p.on("pageerror", (e) => errors.push(e.message));
    await p.route("**/*", (route) => {
      const url = new URL(route.request().url());
      if (url.origin !== "https://lafz.test") return route.abort();
      const name = url.pathname.startsWith("/data/")
        ? url.pathname.slice(1)
        : "index.html";
      requests.push(name);
      if (!files.has(name)) return route.fulfill({ status: 404 });
      return route.fulfill({
        body: execFileSync("unzip", ["-p", archive, name], {
          maxBuffer: 26 * 1024 ** 2,
        }),
        contentType:
          name === "index.html"
            ? "text/html; charset=utf-8"
            : name.endsWith(".woff2")
              ? "font/woff2"
              : "application/gzip",
      });
    });
    await p.goto("https://lafz.test/word/khayal?lang=ur-en");
    await expect(p.locator("article h1").first()).toHaveText("خیال", {
      timeout: 40000,
    });
    expect(requests.some((n) => n.startsWith("data/notes"))).toBe(false);
    await p.locator(".notes summary").first().click();
    await expect(p.locator(".wordNotes .attribution").first()).toBeVisible();
    expect(requests.some((n) => n.startsWith("data/notes"))).toBe(true);
    await p.locator("#q").fill("kitabein");
    await p.locator("#q").press("Enter");
    await expect(p.locator("article h1").first()).toHaveText("کتاب");
    await p.reload();
    await expect(p.locator("article h1").first()).toHaveText("کتاب", {
      timeout: 40000,
    });
    expect(errors).toEqual([]);
    console.log(
      "Static archive, direct routes, raw gzip, lazy notes and reload passed",
    );
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
