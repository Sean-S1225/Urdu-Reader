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
    const p = await browser.newPage({
      offline: true,
      viewport: { width: 1280, height: 880 },
    });
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.setDefaultTimeout(15000);
    const open = async (file) =>
      p.goto(pathToFileURL("artifacts/" + file).href);
    const loc = (s) => p.locator(s);
    await open("Lafz.html");
    await expect(loc("#q")).toBeEnabled({ timeout: 30000 });
    const search = async (word) => {
      await loc("#q").fill(word);
      await loc("#q").press("Enter");
      await expect(p).toHaveTitle(word + " · Lafz");
    };
    const peek = async (k) =>
      loc('[data-peek="' + k + '"] summary')
        .first()
        .click();
    await search("آنکنا");
    await loc("#reading").getByText("Also found in").click();
    await peek("monoUr");
    await expect(loc('[data-peek="monoUr"]')).toContainText("تخمینہ");
    await search("لچک");
    await peek("platts");
    await expect(loc('[data-peek="platts"]')).toContainText("flexibility");
    await search("printer");
    await peek("englishUr");
    await expect(loc('[data-peek="englishUr"] [data-word="طبع"]')).toHaveCount(
      0,
    );
    await search("property");
    await peek("englishUr");
    await expect(loc('[data-peek="englishUr"]')).toContainText("AI review");
    await search("کتاب");
    await loc("#reading").getByText("Inflections").click();
    const grid = loc(".paradigm[open]").first();
    await grid.locator("[data-wiki]").click();
    await expect(grid.locator("[data-wiki]")).toHaveCount(0);
    for (const [lemma, example] of [
      ["کتاب", "کتابیں"],
      ["किताब", "किताबें"],
    ]) {
      if (lemma === "किताब") {
        await search(lemma);
        await loc("#reading").getByText("Inflections").click();
      }
      await p.setViewportSize({ width: 390, height: 820 });

      await expect(grid.locator("td.current")).toHaveCount(0);
      const target = grid
        .locator('button[aria-label^="' + example + ' ·"]')
        .first();
      const n = parseInt(await target.innerText());
      await grid.scrollIntoViewIfNeeded();
      expect(await p.evaluate(() => document.body.scrollWidth)).toBe(390);
      await p.screenshot({
        path: "reports/m15/" + (lemma === "کتاب" ? "ur" : "hi") + "-table.png",
      });
      await target.click();
      await expect(loc("#out h2").first()).toContainText(n + " examples");
      const wiki = loc(".sentence")
        .filter({ has: loc('a[href*="wikipedia.org/?curid="]') })
        .first();
      await expect(wiki).toContainText("CC BY-SA");
      await expect(wiki.locator("mark").first()).toHaveText(example);
      await expect(wiki.locator("summary")).toHaveCount(0);
      await loc("#reading").getByText("Back to inflections").click();
      await expect(target).toBeFocused();
    }
    await p.setViewportSize({ width: 1200, height: 692 });
    await search("پھول");
    await loc("#reading").getByText("Inflections").click();
    await expect(
      grid.locator("td").getByText("پھول", { exact: true }),
    ).toHaveCount(4);
    await expect(grid.locator("td.current")).toHaveCount(0);
    await expect(
      grid.locator('button[aria-label="پھول · 10 exact examples"]'),
    ).toHaveCount(4);
    await grid.screenshot({ path: "reports/m15/flower-table.png" });
    await search("پھولوں");
    await loc("#reading").getByText("Inflections").click();
    await expect(grid.locator("td.current bdi")).toHaveText("پھولوں");
    await loc("#sources").click();
    await loc('[data-jump="example-options"]').click();
    await expect(loc('[data-set="wiki"]')).toBeChecked();
    await p.screenshot({ path: "reports/m15/sources.png" });
    await loc('[data-set="wiki"]').uncheck();
    await loc("#close").click();
    await search("کتاب");
    await loc("#reading").getByText("Inflections").click();
    await expect(grid.locator("[data-wiki]")).toBeVisible();
    await open("community/Platts-review.html");
    await expect(loc("#reveal")).toBeDisabled();
    await loc("#word").fill("انفعال");
    await loc("#excerpt").fill("test");
    await loc("#reveal").click();
    await expect(loc("#draft")).toContainText("blush");
    await loc("#next").click();
    await expect(loc("#comparison")).toBeHidden();
    await loc("#prev").click();
    await loc("#excerpt").fill("second");
    await p.reload();
    await expect(loc("#excerpt")).toHaveValue("second");
    const event = p.waitForEvent("download");
    await loc("#download").click();
    const dl = await event;
    const review = JSON.parse(fs.readFileSync(await dl.path(), "utf8"));
    expect(review.notes["45"].firstReading.excerpt).toBe("test");
    expect(review.notes["45"].excerpt).toBe("second");
    expect(errors).toEqual([]);
    console.log(
      "PASS source screening, two scripts, exact counts, mobile, source selection and blind review export",
    );
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
