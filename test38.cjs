// Local simulation of the candidate's static routing rules. No external requests.
const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { execFileSync } = require("node:child_process");
const archive = process.argv[2] || "artifacts/Lafz-Web-M38.zip";
const read = (name) =>
  execFileSync("unzip", ["-p", archive, name], { maxBuffer: 26 * 1024 ** 2 });
const files = new Set(
  execFileSync("unzip", ["-Z1", archive], { encoding: "utf8" })
    .trim()
    .split("\n"),
);
const routes = String(read("_redirects"))
  .trim()
  .split("\n")
  .map((r) => r.split(" "));
const headers = String(read("_headers"));
expect(files.size).toBe(40);
expect(headers).toContain("noindex");
expect(headers).toContain("immutable");
const origin = "https://lafz.test";
(async () => {
  const b = await chromium.launch({ channel: "chromium", headless: true });
  try {
    const p = await b.newPage({ viewport: { width: 320, height: 720 } });
    const errors = [],
      foreign = [];
    let failFirst;
    const slow = new Promise((resolve) => {
      failFirst = resolve;
    });
    let cores = 0,
      notes = 0;
    p.on("pageerror", (e) => errors.push(e.message));
    await p.addInitScript(() =>
      localStorage.setItem(
        "lafz-web",
        JSON.stringify({
          saved: null,
          settings: { order: null, hidden: 9, layout: "compact" },
        }),
      ),
    );
    await p.route("**/*", async (route) => {
      const url = new URL(route.request().url());
      if (url.origin !== origin) {
        foreign.push(url.href);
        return route.abort();
      }
      let file = url.pathname.slice(1) || "index.html";
      for (const [match, target, status] of routes) {
        if (
          match.endsWith("*")
            ? url.pathname.startsWith(match.slice(0, -1))
            : url.pathname === match
        ) {
          expect(status).toBe("200");
          file = target.slice(1);
          break;
        }
      }
      if (!files.has(file) || file.startsWith("_"))
        return route.fulfill({
          status: 404,
          body: read("404.html"),
          contentType: "text/html",
        });
      if (file.startsWith("data/core") && ++cores === 1) {
        await slow;
        return route.fulfill({ status: 503 });
      }
      if (file.startsWith("data/notes") && ++notes === 1)
        return route.fulfill({ status: 404 });
      return route.fulfill({
        body: read(file),
        contentType: file.endsWith(".html")
          ? "text/html; charset=utf-8"
          : file.endsWith(".woff2")
            ? "font/woff2"
            : "application/gzip",
      });
    });
    await p.goto(origin + "/word/khayal?lang=ur-en", {
      waitUntil: "domcontentloaded",
    });
    await expect(p.locator("#loading")).toContainText("Still loading");
    failFirst();
    await expect(p.locator("#retry")).toBeVisible();
    await p.locator("#retry").click();
    const heading = p.locator("article h1").first();
    await expect(heading).toHaveText("خیال", { timeout: 30000 });
    expect(notes).toBe(0);
    const detail = p.locator(".notes summary").first();
    await detail.click();
    await expect(p.locator(".wordNotes").first()).toContainText("retry");
    await detail.click();
    await detail.click();
    await expect(p.locator(".wordNotes .attribution").first()).toBeVisible();
    await p.locator("#credits").click();
    await expect(p.locator("#licenses")).toBeFocused();
    await expect(p.locator("#licenses")).toBeInViewport();
    await p.keyboard.press("Escape");
    await p.locator("#sources").click();
    await expect(p.locator("#inside h2")).toBeInViewport();
    for (const id of [
      "dictionaries",
      "example-options",
      "preferences",
      "licenses",
    ]) {
      await p.locator("[data-jump=" + id + "]").click();
      await expect(p.locator("#" + id)).toBeFocused();
    }
    await p.keyboard.press("Escape");
    await p.locator("#sent").click();
    await expect(p.locator("#q")).toHaveValue("khayal");
    await p.reload();
    await expect(p.locator("#q")).toHaveValue("khayal", { timeout: 30000 });
    await p.locator("#word").click();
    await expect(heading).toHaveText("خیال");
    await p.locator("#saved").click();
    await expect(p.locator("#out")).toContainText("Saved words");
    await p.goBack();
    await expect(heading).toHaveText("خیال");
    for (const w of [320, 390, 768, 1280]) {
      await p.setViewportSize({ width: w, height: 820 });
      await p.evaluate(() => document.fonts.ready);
      const width = await p.evaluate(
        () => document.documentElement.scrollWidth,
      );
      expect(width, "Viewport " + w).toBeLessThanOrEqual(w);
      if (w === 390)
        await p.screenshot({
          path: archive.endsWith("M39.zip")
            ? "reports/m39/mobile.png"
            : "reports/m38/mobile.png",
        });
    }
    await p.locator("#q").fill("کتاب");
    await p.locator("#q").press("Enter");
    await expect(heading).toHaveText("کتاب");
    await expect(p.locator("#announcement")).toContainText("کتاب");
    const response = await p.goto(origin + "/data/missing.json.gz");
    expect(response.status()).toBe(404);
    expect(errors).toEqual([]);
    expect(foreign).toEqual([]);
    console.log(
      "Archive recovery, direct routes, bad preferences, notes, credits, mobile and history passed",
    );
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
