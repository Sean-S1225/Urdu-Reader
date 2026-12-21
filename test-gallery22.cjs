const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { pathToFileURL } = require("node:url");
(async () => {
  const b = await chromium.launch({ channel: "chromium", headless: true });
  try {
    const p = await b.newPage({
      offline: true,
      viewport: { width: 1360, height: 970 },
    });
    p.on("pageerror", (e) => console.error(e.message));
    await p.goto(pathToFileURL("artifacts/Lafz-Reading-Room.html").href);
    await expect(p.locator("img")).toHaveCount(6);
    expect(
      await p.evaluate(() =>
        [...document.images].every((el) => el.naturalWidth > 0),
      ),
    ).toBeTruthy();
    await p.screenshot({ path: "reports/m22/room.png" });
    await p.getByText("Phone", { exact: true }).click();
    await expect(p.locator(".phone").first()).toBeVisible();
    await p.setViewportSize({ width: 375, height: 850 });
    expect(await p.evaluate(() => document.documentElement.scrollWidth)).toBe(
      375,
    );
    await p.selectOption("#trial", "pul?lang=ur-en");
    await p.locator(".open").first().click();
    await expect(p.locator("article h1").first()).toHaveText("پل", {
      timeout: 60000,
    });
    await expect(p.locator("body")).toHaveAttribute("data-design", "reference");
    console.log("Reading room PASS");
  } finally {
    await b.close();
  }
})();
