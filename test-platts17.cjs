const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { serve } = require("./serve16.cjs");
const { pathToFileURL } = require("node:url");
(async () => {
  const browser = await chromium.launch({
    headless: true,
    channel: "chromium",
  });
  const website = await serve("web", 0),
    site = await serve("local", 0);
  const p = await browser.newPage({ viewport: { width: 1350, height: 870 } });
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  try {
    for (const path of [
      "/Platts-finder.html",
      "/community/Platts-review-17.html",
      "/platts-scans/1-21.png",
    ]) {
      expect((await p.request.get(website.origin + path)).status()).toBe(404);
      expect((await p.request.get(site.origin + path)).status()).toBe(200);
    }
    for (const url of [
      site.origin + "/Platts-finder.html",
      pathToFileURL("artifacts/Platts-finder.html").href,
    ]) {
      await p.goto(url + "#v=1&p=403");
      const img = p.locator("#img");
      await expect(p.locator("#q")).toBeEnabled({ timeout: 30000 });
      await expect(img).toHaveAttribute("src", "platts-scans/1-403.png");
      await img.evaluate((im) => im.decode());
      await p.fill("#q", "خطاب");
      await p.press("#q", "Enter");
      await expect(p.locator("#results button").first()).toContainText(
        "AI-assisted draft",
      );
      await expect(p.locator("#spot")).toBeVisible();
      await p.screenshot({ path: "reports/m17/facsimile.png" });
      await p.click("[data-term=flower]");
      await expect(p.locator("#results")).toContainText("OCR");
      await p
        .locator("#results button")
        .filter({ hasText: "OCR" })
        .first()
        .click();
      await img.evaluate((im) => im.decode());
      await p.screenshot({ path: "reports/m17/ocr-hit.png" });
      await p.click("#plus");
      await p.click("#next");
      await expect(p.locator("#spot")).toBeHidden();
      console.log("Finder PASS", await p.locator("#count").textContent());
    }
    await p.goto(site.origin + "/community/Platts-review-17.html");
    await expect(p.locator("#count")).toContainText("of 88");
    await expect(p.locator("#reveal")).toBeDisabled();
    await p.selectOption("#status", "Uncertain");
    await p.click("#reveal");
    await expect(p.locator("#comparison")).toBeVisible();
    await p.click("#skip");
    await expect(p.locator("#count")).toHaveText("2 of 88");
    expect(errors).toEqual([]);
    console.log("Review PASS");
  } finally {
    await browser.close();
    site.server.close();
    website.server.close();
  }
})().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
