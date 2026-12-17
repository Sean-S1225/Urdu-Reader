const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { pathToFileURL } = require("node:url");

(async () => {
  const browser = await chromium.launch({
    channel: "chromium",
    headless: true,
  });
  try {
    const page = await browser.newPage({
      viewport: { width: 390, height: 800 },
    });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await page.route(/^https?:/, (r) => r.abort());
    await page.goto(pathToFileURL("reports/reader5/index.html").href);
    const first = page.locator("article").first();
    await expect(first).toContainText("bowler");
    await page.locator("#q").fill("विद्यालय");
    await expect(
      page.locator("article").filter({ hasText: "ودیالیہ" }).first(),
    ).toContainText("school");
    await page.locator("#q").fill("پولیس");
    const ai = page.locator("article").filter({ hasText: "police force" });
    await expect(ai).toHaveCount(0);
    await page.locator('input[value="Editorial"]').check();
    await expect(ai.first()).toContainText("AI-assisted");
    await page.locator("#q").fill("ایمبولنس");
    await expect(first).toContainText("ambulance");
    await first.locator("summary").click();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    await page.goto(pathToFileURL("reports/hindi/index.html").href);
    await expect(first).toContainText("आम");
    await page.locator("#q").fill("विद्यालय");
    await expect(first).toContainText("school");
    await expect(first).toContainText("ودیالیہ");
    await page.locator("#q").fill("کتاب");
    await expect(
      page.locator("article").filter({ hasText: "किताब" }).first(),
    ).toContainText("book");
    await page.locator("#q").fill("लड़का");
    await expect(first).toContainText("boy");
    expect(errors).toEqual([]);
    console.log("Offline index passed search, opt-in and mobile width checks");
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
