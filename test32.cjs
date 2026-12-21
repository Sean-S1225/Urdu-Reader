const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { pathToFileURL } = require("node:url");

(async () => {
  const browser = await chromium.launch({ channel: "chromium", headless: true });
  try {
    const p = await browser.newPage({ offline: true });
    const errors = [];
    p.on("pageerror", err => errors.push(err.message));
    await p.goto(pathToFileURL("reports/m32/review.html").href);
    await expect(p.locator("#count")).toHaveText("90 drafts");
    await p.selectOption("#view", "form");
    await expect(p.locator("#count")).toHaveText("522 grammatical cells");
    await p.selectOption("#finding", "reviewed context");
    await expect(p.locator("#count")).toHaveText("66 grammatical cells");
    await p.locator("#query").fill("دیوار");
    await expect(p.locator("article:visible")).toHaveCount(1);
    await expect(p.locator("article:visible")).toContainText("دیواریں");
    await p.setViewportSize({width:375,height:780});
    expect(await p.evaluate(()=>document.body.scrollWidth)).toBeLessThanOrEqual(375);
    await p.setViewportSize({width:1280,height:900});
    await p.goto(pathToFileURL("artifacts/Lafz.html").href);
    const input = p.locator("#q");
    await expect(input).toBeEnabled({timeout:45000});
    for (const [word,show] of [["کتاب",true],["دیوار",false],["गेंद",false],["किताब",true]]) {
      await input.fill(word);
      await input.press("Enter");
      await expect(p).toHaveTitle(word+" · Lafz");
      const main = p.locator("#out article.card").first();
      await expect(main).toContainText(word);
      await expect(main.locator("details.paradigm")).toHaveCount(show ? 1 : 0);
    }
    expect(errors).toEqual([]);
    console.log("Review filters, mobile width, live Urdu and Hindi quarantine checks passed");
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
