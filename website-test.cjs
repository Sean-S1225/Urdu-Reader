const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { pathToFileURL } = require("node:url");
const fs = require("node:fs");
(async () => {
  const browser = await chromium.launch({
    channel: "chromium",
    headless: true,
  });
  try {
    for (const profile of ["Lafz", "Lafz-web-preview"]) {
      const p = await browser.newPage({
        viewport: { width: 1360, height: 990 },
        offline: true,
      });
      const errors = [];
      p.on("pageerror", (err) => errors.push(err.message));
      p.setDefaultTimeout(10000);
      await p.goto(pathToFileURL("artifacts/" + profile + ".html").href);
      const out = p.locator("#out"),
        q = p.locator("#q");
      const search = async (w, match) => {
        await q.fill(w);
        await q.press("Enter");
        await expect(out).toContainText(match, { timeout: 3000 });
      };
      await expect(out).toContainText("What do you think?", { timeout: 20000 });
      if (profile === "Lafz") {
        await p.screenshot({ path: "reports/companions/desktop.png" });
        await p.setViewportSize({ width: 390, height: 850 });
        await p.screenshot({ path: "reports/companions/mobile.png" });
        expect(await p.evaluate(() => document.body.scrollWidth)).toBe(390);
        await p.setViewportSize({ width: 1360, height: 990 });
        await p.locator(".mark").first().click();
        await p.locator("#saved").click();
        await expect(out).toContainText("Saved words");
        await out.locator("button").first().click();
        await expect(out).toContainText("What do you think?");
      }
      await expect(out.locator(".sample .token").first()).toBeVisible();
      await p.locator("#sources").click();
      await p.locator('[data-set="translations"]').uncheck();
      await p.locator("#close").click();
      await out.locator(".sample summary").first().click();
      await expect(out.locator(".sample details").first()).toContainText(
        "What do you think?",
      );
      await p.locator("#sources").click();
      await p.locator('[data-set="translations"]').check();
      await p.locator("#close").click();
      await search("kitAAb", "کتاب");
      await expect(out).toContainText("किताब");
      await search("كتاب", "Urdu Reader");
      await search("کتابوں", "plural");
      await search("किताबों", "I am writing a book.");
      await search("aam", "Matching words");
      await search("آم", "Urdu Reader");
      await expect(out.locator("article").first()).toContainText("mango");
      expect(
        (await out.locator("article").allTextContents()).join(" "),
      ).not.toContain("ordinary");
      await search("आम", "common man");
      await search("mango", "English lookup");
      const table = out.locator(".table");
      await expect(table.first()).toContainText("آم");
      await expect(table.first()).toContainText("आम");
      expect((await table.allTextContents()).join(" ")).not.toContain("عام");
      await search("water", "inorganic compound");
      await p.setViewportSize({ width: 390, height: 850 });
      expect(await p.evaluate(() => document.body.scrollWidth)).toBe(390);
      await p.setViewportSize({ width: 1360, height: 990 });
      await expect(out.locator('[data-word="پانی"]').first()).toBeVisible();
      await expect(out.locator('[data-word="पानी"]').first()).toBeVisible();
      await p.screenshot({ path: "reports/english/water.png" });
      await p.locator("#language").selectOption("hi");
      await expect(out.locator('[data-word="پانی"]')).toHaveCount(0);
      await p.locator("#language").selectOption("");
      await search("man", "adult male human");
      await out.locator('[data-direction="roman"]').click();
      await expect(out).toContainText("मन");
      await out.locator('[data-direction="english"]').click();
      await expect(out).toContainText("adult male human");
      await search("ڈکشنری", "dictionary");
      await search("डिक्शनरी", "dictionary");
      await p.locator("#sources").click();
      await p.locator('[data-set="tables"]').uncheck();
      await p.locator("#close").click();
      await search("water", "Matching definitions");
      await expect(table).toHaveCount(0);
      await expect(out).toContainText("पानी");
      await search("پولیس", "No exact match");
      await p.locator("#sources").click();
      if (profile === "Lafz") {
        await p.locator('[data-set="Editorial"]').check();
        await p.locator('[data-set="parallel"]').check();
      } else
        expect(
          await p
            .locator('[data-set="Editorial"],[data-set="parallel"]')
            .count(),
        ).toBe(0);
      await p.locator('[data-set="Extended"]').check();
      await p.locator("#close").click();
      if (profile === "Lafz")
        await expect(out).toContainText("AI-assisted original");
      await search("چیتاونی", "Generated Urdu");
      await search("ख़याल", "What do you think?");
      await p.locator("#sent").click();
      await expect(out).toContainText("examples for");
      await search("आम", "Water is a common chemical substance.");
      const water = out
        .locator(".sentence")
        .filter({ hasText: "Water is a common chemical substance." })
        .first();
      const price = out
        .locator(".sentence")
        .filter({ hasText: "What is the price of mangoes?" })
        .first();
      for (const card of [water, price]) {
        await expect(card.locator("p mark")).toHaveText("आम");
        await expect(card.locator("em mark")).toHaveText("ām");
      }
      await expect(out.locator(".sentence").first()).toContainText(
        "common man",
      );
      await p.screenshot({ path: "reports/companions/sentences.png" });
      await search('"आम का दाम"', "What is the price of mangoes?");
      await expect(price.locator("p mark")).toHaveText("आम का दाम");
      await expect(water).toHaveCount(0);
      await search("خیال", "imagination");
      await expect(
        out
          .locator(".sentence")
          .filter({ hasText: "This is all in your imagination!" })
          .first()
          .locator("p mark"),
      ).toContainText("الوں");
      await p.locator("#match-mode").selectOption("exact");
      await expect(
        out
          .locator(".sentence")
          .filter({ hasText: "This is all in your imagination!" }),
      ).toHaveCount(0);
      await p.locator("#match-mode").selectOption("forms");
      if (profile === "Lafz") await search("چلو کچھ نہ کچھ", "Akmal_Butt");
      await search("<img onerror=alert(1)>", "0 examples");
      expect(await p.locator("img").count()).toBe(0);
      expect(errors).toEqual([]);
      console.log(profile, "PASS");
      await p.close();
    }
    const explorer = await browser.newPage({ offline: true });
    await explorer.goto(pathToFileURL("artifacts/English-coverage.html").href);
    await expect(explorer.locator("#count")).toHaveText("5,023 spellings");
    await explorer.locator("#single").check();
    await explorer.locator("#names").check();
    await expect(explorer.locator("#count")).toHaveText("1,898 spellings");
    await explorer.locator("#lang").selectOption("hi");
    await expect(explorer.locator("#count")).toHaveText("5,369 spellings");
    await explorer.locator("#query").fill("डिक्शनरी");
    await expect(explorer.locator("#list")).toContainText("dictionary");
    await explorer.locator(".record a[lang]").first().click();
    await expect(explorer.locator("#out")).toContainText("dictionary", {
      timeout: 20000,
    });
    console.log("Coverage explorer PASS");
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
