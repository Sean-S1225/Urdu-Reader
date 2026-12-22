const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { pathToFileURL } = require("node:url");
const fs = require("node:fs");
const dir = "reports/m35";
fs.mkdirSync(dir, { recursive: true });
const target = process.argv[2] || "Lafz.html";
const baseline = target === "Lafz-M34.html";
const cases = [
  ["phul phool phuul", "پھول", "फूल"],
  ["pul", "پل", "पुल"],
  ["khayal khayaal xayal", "خیال", "ख़याल"],
  ["azadi azaadi", "آزادی", "आज़ादी"],
  ["fehrist fihrist", "فہرست", "फ़ेहरिस्त"],
  ["mohabbat muhabbat", "محبت", "मुहब्बत"],
  ["kitabein kitaben", "کتابیں", "किताबें"],
  ["kitabon", "کتابوں", "किताबों"],
  ["ladke larke", "لڑکے", "लड़के"],
  ["ladkon larkon", "لڑکوں", "लड़कों"],
  ["ladkiyan larkiyan", "لڑکیاں", "लड़कियाँ"],
  ["ladkiyon larkiyon", "لڑکیوں", "लड़कियों"],
  ["kutton", "کتوں", "कुत्तों"],
  ["achha accha", "اچھا", "अच्छा"],
  ["paani pani", "پانی", "पानी"],
  ["zindagi zindagee", "زندگی", "ज़िंदगी"],
  ["main", "میں", "मैं"],
];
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
    p.on("pageerror", (err) => errors.push(err.message));
    const t = Date.now();
    await p.goto(pathToFileURL("artifacts/" + target).href);
    const input = p.locator("#q");
    await expect(input).toBeEnabled({ timeout: 60000 });
    const ready = Date.now() - t;
    const results = await p.evaluate((rows) => {
      const results = [];
      for (const [langId, col] of [
        ["ur-en", 1],
        ["hi-en", 2],
      ]) {
        setDirection(langId);
        for (const row of rows)
          for (const key of row[0].split(" ")) {
            const start = performance.now();
            const top = romanCandidates(key)[0]?.surface || "";
            results.push({
              langId,
              key,
              expected: row[col],
              top,
              ok: norm(top) === norm(row[col]),
              ms: performance.now() - start,
            });
          }
      }
      setDirection("");
      return results;
    }, cases);
    const failed = results.filter((x) => !x.ok);
    fs.writeFileSync(
      dir + "/" + target + ".json",
      JSON.stringify({ ready, results }, null, 2),
    );
    console.log(
      target,
      ready,
      "ms to ready",
      results.length - failed.length,
      "/",
      results.length,
      "correct",
      failed.map((x) => [x.langId, x.key, x.top]),
    );
    if (baseline) return;
    expect(failed).toEqual([]);
    async function search(w) {
      await input.fill(w);
      await input.press("Enter");
      await expect(p).toHaveTitle(w + " · Lafz");
      await p.evaluate(() => document.fonts.ready);
    }
    const head = p.locator("article h1").first();
    await search("main");
    await expect(p.locator("#out")).toContainText("English lookup");
    await p.selectOption("#language", "ur-en");
    await search("pul");
    await expect(head).toHaveText("پل");
    await expect(p.locator(".alternates")).toContainText("پھول");
    await search("kitabein");
    await expect(head).toHaveText("کتاب");
    await p.locator(".paradigm summary").first().click();
    await expect(p.locator("td.current").first()).toContainText("کتابیں");
    await search("kitaabz");
    await expect(p.locator(".corrections")).toContainText("کتاب");
    await expect(head).toHaveCount(0);
    await search("اَزادی");
    await expect(head).toHaveText("آزادی");
    await search("मोहब्बत");
    await expect(head).toHaveText("मुहब्बत");
    await search("ladkiyon");
    await expect(head).toHaveText("लड़की");
    await input.fill("kitab");
    await expect(p.locator("#suggest button").first()).toContainText("किताब");
    await input.press("ArrowDown");
    await input.press("Enter");
    await expect(head).toHaveText("किताब");
    await search("आम");
    await expect(p.locator(".homographs button")).toHaveCount(3);
    await expect(
      p.locator("article.card").first().locator(".sample"),
    ).toHaveCount(0);
    await p.locator(".homographs button").nth(1).click();
    await expect(p.locator("article.card").nth(1)).toBeFocused();
    await expect(
      p.locator("article.card").nth(1).locator(".sense .sample"),
    ).toHaveCount(1);
    await search("फ़ेहरिस्त");
    if (target === "Lafz.html") {
      await p.locator("[data-companion]").click();
      await expect(p.locator(".companion .sample mark").first()).toHaveText(
        "فہرست",
      );
      expect(await p.evaluate(() => settings.parallel || settings.wiki)).toBe(
        false,
      );
    }
    await p.locator("[data-other-examples]").click();
    await expect(input).toHaveValue("فہرست");
    await expect(p.locator("#language")).toHaveValue("ur-en");
    await p.goBack();
    await expect(input).toHaveValue("फ़ेहरिस्त");
    await expect(p.locator("#language")).toHaveValue("hi-en");
    await search("خیال");
    await expect(p.locator(".sense").first().locator(".sample")).toHaveCount(1);
    await expect(p.locator(".formCounts").first()).toContainText(
      "spellings in examples",
    );
    for (const w of ["خیال", "فہرست", "आम", "پڑھنا", "کتاب", "main"]) {
      await p.selectOption("#language", "");
      await search(w);
      for (const width of [1280, 375, 320]) {
        await p.setViewportSize({ width, height: 870 });
        expect(
          await p.evaluate(() => document.documentElement.scrollWidth),
          w,
        ).toBe(width);
        if (width !== 320)
          await p.screenshot({ path: dir + "/" + w + width + ".png" });
      }
    }
    expect(errors).toEqual([]);
    console.log("Entry flow and mobile checks passed");
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
