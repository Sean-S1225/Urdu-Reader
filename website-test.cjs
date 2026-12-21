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
      await p.goto(
        pathToFileURL("artifacts/" + profile + ".html").href + "#word/خیال",
      );
      const out = p.locator("#out"),
        q = p.locator("#q");
      const search = async (w, match) => {
        await q.fill(w);
        await q.press("Enter");
        await expect(out).toContainText(match, { timeout: 3000 });
      };
      await expect(out).toContainText("What do you think?", { timeout: 20000 });
      if (profile === "Lafz") {
        const peek = (k) => out.locator('[data-peek="' + k + '"]');
        const visibility = (k) => p.locator('[data-visibility="' + k + '"]');
        await search("آپ", "Also found in");
        await expect(peek("platts").locator("img")).toHaveCount(0);
        await peek("platts").locator("summary").click();
        await expect(peek("platts")).toContainText("AI-assisted excerpt");
        await peek("platts").locator("img").first().scrollIntoViewIfNeeded();
        expect(
          await peek("platts")
            .locator("img")
            .first()
            .evaluate(async (el) => {
              await el.decode();
              return el.naturalWidth > 0;
            }),
        ).toBeTruthy();
        await search("main", "English lookup");
        await peek("englishUr").locator("summary").click();
        await expect(peek("englishUr")).toContainText("عظیم");
        await p.locator("#language").selectOption("hi");
        await expect(peek("englishUr")).toHaveCount(0);
        await p.locator("#language").selectOption("");
        await search("وعدہ کرنا", "Also found in");
        await peek("englishPhrases").locator("summary").click();
        await expect(peek("englishPhrases")).toContainText("promise");
        await expect(
          peek("englishPhrases").locator('a[href$="oldid=97994"]'),
        ).toBeVisible();
        await search("travel", "English lookup");
        await peek("englishPhrases").locator("summary").click();
        await expect(peek("englishPhrases")).toContainText("سفر کرنا");
        await search("عدل", "Also found in");
        await peek("ar").locator("summary").click();
        await expect(peek("ar")).toContainText("عَدْل");
        await search("پانی", "Urdu Reader");
        await peek("monoUr").locator("summary").click();
        await expect(peek("monoUr")).toContainText("آکسيجن");
        await p.locator("#sources").click();
        await visibility("monoUr").selectOption("show");
        await visibility("platts").selectOption("hide");
        await p.locator('[data-move="Hindi"][data-delta="-1"]').click();
        await p.locator("#close").click();
        await p.reload();
        await expect(out.locator(".evidence")).toContainText("آکسيجن", {
          timeout: 30000,
        });
        await search("آپ", "Urdu Reader");
        await expect(peek("platts")).toHaveCount(0);
        await p.locator("#sources").click();
        await expect(p.locator("[data-visibility]").first()).toHaveAttribute(
          "data-visibility",
          "Hindi",
        );
        await visibility("platts").selectOption("peek");
        await visibility("monoUr").selectOption("peek");
        await p.locator("#close").click();
        await expect(peek("platts").locator("img")).toHaveCount(0);
        await search("خیال", "What do you think?");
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
      if (profile === "Lafz") {
        await search("دستیاب", "available");
        await expect(out).toContainText("AI-assisted selection");
        await expect(out).not.toContainText("AI-assisted original");
        await search("خوشبوئیں", "خوشبو");
        await search("मुलाकात", "without nukta");
      } else {
        await search("मुलाकात", "Similar spelling");
        await expect(out.locator("article h1").first()).toHaveText("मुलाक़ात");
      }
      await expect(out).toContainText("Hindi Reader");
      await search("kitAAb", "کتاب");
      await p.locator("#language").selectOption("ur");
      await expect(out).toContainText("No English matches");
      await p.locator("#language").selectOption("");
      await search("كتاب", "Urdu Reader");
      for (const [w, form] of [
        ["پڑھنا", "پڑھتی ہوں"],
        ["पढ़ना", "पढ़ती हूँ"],
        ["کرنا", "کرتا ہوں"],
        ["करना", "करता हूँ"],
      ]) {
        await search(w, "Conjugation");
        const grid = out.locator(".paradigm").first();
        await grid.locator("summary").click();
        await expect(grid).toContainText(form);
        await expect(grid).not.toContainText("error-unrecognized");
      }
      for (const [w, form] of [
        ["کتاب", "کتابیں"],
        ["किताब", "किताबें"],
      ]) {
        await search(w, "Declension");
        const grid = out.locator(".paradigm").first();
        await grid.locator("summary").click();
        await expect(grid).toContainText(form);
        await expect(grid.locator("tbody tr")).toHaveCount(3);
        await p.setViewportSize({ width: 390, height: 840 });
        expect(await p.evaluate(() => document.body.scrollWidth)).toBe(390);
        const example = grid.locator("button[data-sentence]").first();
        const needle = (await example.getAttribute("data-sentence")).slice(
          1,
          -1,
        );
        const count = parseInt(await example.innerText());
        await example.click();
        await expect(out.locator("h2").first()).toContainText(
          count + " examples",
        );
        await expect(p.locator("#match-mode")).toBeDisabled();
        await expect(out.locator("mark").first()).toBeVisible();
        await expect(q).toHaveValue('"' + needle + '"');
        await p.locator("#word").click();
        await p.setViewportSize({ width: 1360, height: 990 });
      }
      await search("کتابوں", "plural");
      await search("किताबों", "I am writing a book.");
      await p.locator("#language").selectOption("hi");
      await search("aam", "English lookup");
      await expect(out.locator("article")).toHaveCount(0);
      await p.locator("#language").selectOption("");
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
      await expect(out).toContainText("Same gloss");
      await expect(out.locator('[data-word="پانی"]').first()).toContainText(
        "Wikipedia #477",
      );
      await p.locator("#sources").click();
      await p.locator('[data-set="frequency"]').uncheck();
      await p.locator("#close").click();
      await expect(out.locator(".frequency")).toHaveCount(0);
      await p.locator("#sources").click();
      await p.locator('[data-set="frequency"]').check();
      await p.locator("#close").click();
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
      await q.fill("main");
      await expect(p.locator("#suggest [data-word]")).toHaveCount(0);
      await q.press("Enter");
      await expect(out).toContainText("मुख्य");
      await expect(out).toContainText("مکھیہ");
      await expect(
        out.locator('[data-word="میں"],[data-word="मैं"],[data-direction]'),
      ).toHaveCount(0);
      await p.locator("#language").selectOption("ur");
      await expect(out).toContainText("main, principal");
      await expect(out.locator('[data-english="principal"]')).toBeVisible();
      await expect(out.locator("details .reverse").first()).toBeHidden();
      await out.locator("details summary").first().click();
      await expect(out.locator("details .reverse").first()).toBeVisible();
      await expect(out.locator('[data-word="मुख्य"]')).toHaveCount(0);
      await p.locator("#language").selectOption("");
      await search("پولیس", "law enforcement agency");
      await expect(out).not.toContainText("AI-assisted");
      await search("ڈکشنری", "dictionary");
      await search("डिक्शनरी", "dictionary");
      await p.locator("#sources").click();
      await p.locator('[data-visibility="tables"]').selectOption("peek");
      await p.locator("#close").click();
      await search("water", "Matching definitions");
      await expect(table).toHaveCount(0);
      await expect(out).toContainText("पानी");
      await search("پولیس", "No exact match");
      await search("کرپشن", "No exact match");
      await p.locator("#sources").click();
      if (profile === "Lafz") {
        await p.locator('[data-visibility="Editorial"]').selectOption("show");
        await p.locator('[data-set="parallel"]').check();
      } else
        expect(
          await p
            .locator('[data-visibility="Editorial"],[data-set="parallel"]')
            .count(),
        ).toBe(0);
      await p.locator('[data-visibility="Extended"]').selectOption("show");
      await p.locator("#close").click();
      if (profile === "Lafz")
        await expect(out).toContainText("AI-assisted original");
      await search("چیتاونی", "Generated Urdu");
      await search("ख़याल", "What do you think?");
      await p.locator("#sent").click();
      await expect(out).toContainText("examples for");
      await search("main", "examples for");
      await expect(
        out.locator(".sentence em mark, .sentence p mark"),
      ).toHaveCount(0);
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
    await explorer.locator("#multiple").check();
    await explorer.locator("#usage").check();
    await expect(explorer.locator("#count")).not.toHaveText("5,369 spellings");
    await explorer.locator("#multiple").uncheck();
    await explorer.locator("#usage").uncheck();
    await explorer.locator("#query").fill("डिक्शनरी");
    await expect(explorer.locator("#list")).toContainText("dictionary");
    await explorer.locator(".record a[lang]").first().click();
    await expect(explorer.locator("#out")).toContainText("dictionary", {
      timeout: 20000,
    });
    console.log("Coverage explorer PASS");
    if (process.argv.includes("--review")) {
      await explorer.goto(
        pathToFileURL("artifacts/community/Compare.html").href,
      );
      await expect(explorer.locator("output")).toHaveText("12,793 pairs");
      await explorer.locator("select").selectOption("ur");
      await expect(explorer.locator("output")).toHaveText("3,408 pairs");
      await explorer.locator("input[type=search]").fill("پانی");
      await expect(explorer.locator("main")).toContainText("water");
      await explorer.goto(pathToFileURL("artifacts/Platts.html").href);
      await expect(explorer.locator("article")).toHaveCount(19);
      expect(
        await explorer
          .locator("img")
          .evaluateAll((imgs) => imgs.every((i) => i.naturalWidth > 700)),
      ).toBe(true);
      await explorer.locator("input").fill("آپ");
      await expect(explorer.locator("output")).toHaveText("2 records");
      await expect(explorer.locator("article:visible").first()).toContainText(
        "Water",
      );
      await expect(explorer.locator("article:visible").last()).toContainText(
        "Self",
      );
      await explorer.goto(
        pathToFileURL("artifacts/community/Platts-500.html").href,
      );
      await expect(explorer.locator("output")).toHaveText("500 drafts");
      await explorer.locator("select").selectOption("plausible");
      await expect(explorer.locator("output")).toHaveText("6 drafts");
      await expect(explorer.locator("main")).toContainText("طوفانی");
      await explorer.locator("article summary").first().click();
      await explorer.goto(
        pathToFileURL("artifacts/community/Vocabulary-review.html").href,
      );
      await expect(explorer.locator("output")).toContainText("1,745 spellings");
      await explorer.locator("#lang").selectOption("hi");
      await expect(explorer.locator("output")).toContainText("2,224 spellings");
      await explorer.locator("#mode").selectOption("variant");
      await expect(explorer.locator("main")).toContainText("मुलाक़ात");
      await explorer.goto(
        pathToFileURL("artifacts/community/Fieldnotes.html").href,
      );
      await expect(explorer.locator("#total")).toHaveText("100 rows");
      await explorer.locator("#slice").selectOption("diff");
      await expect(explorer.locator("#total")).toHaveText("16 rows");
      await explorer.locator("#view").selectOption("phrases");
      await explorer.locator("#slice").selectOption("new");
      await expect(explorer.locator("#total")).toHaveText("24 rows");
      await expect(explorer.locator("#cases")).toContainText("وعدہ کرنا");
      await explorer.locator("#language").selectOption("hi");
      await expect(explorer.locator("#total")).toHaveText("537 rows");
      console.log("Lookup probes and phrase browser PASS");
      await explorer.goto(
        pathToFileURL("artifacts/community/Apertium.html").href,
      );
      const pairs = explorer.locator("#results");
      await expect(pairs).toContainText("آم");
      await expect(pairs).toContainText("عام");
      await expect(pairs).toContainText("Adjective");
      await explorer.locator("#lookup").fill("किताब");
      await expect(pairs).not.toContainText("قطب");
      await expect(pairs).toContainText("کتاب");
      console.log("Source comparison, vocabulary, Platts and Apertium PASS");
    }
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
