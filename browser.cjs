const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const path = require("node:path"),
  fs = require("node:fs");
const v4 = process.argv.includes("--v4");
const ext = path.resolve(process.argv.slice(2).find(arg => arg !== "--v4") || "../yomitan/ext");
(async () => {
  const ctx = await chromium.launchPersistentContext("", {
    channel: "chromium",
    headless: true,
    viewport: { width: 1240, height: 900 },
    args: ["--disable-extensions-except=" + ext, "--load-extension=" + ext],
  });
  ctx.setDefaultTimeout(8000);
  const notes = [];
  const fields = {
    Word: "{expression}",
    Sentence: "{sentence}",
    Surface: "{cloze-body}",
    Before: "{cloze-prefix}",
    After: "{cloze-suffix}",
    Meaning: "{glossary}",
  };
  const mock = require("node:http").createServer(async (req, res) => {
    let body = "";
    for await (const chunk of req) body += chunk;
    const { action, params } = JSON.parse(body);

    const answers = {
      version: 6,
      deckNames: ["Sandbox"],
      modelNames: ["Urdu"],
      modelFieldNames: Object.keys(fields),
      canAddNotes: params?.notes?.map(() => true),
      canAddNotesWithErrorDetail: params?.notes?.map(() => ({
        canAdd: true,
        error: null,
      })),
      addNote: 12345,
      multi: [],
    };
    if (action === "addNote") notes.push(params.note.fields);
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify(answers[action] ?? null));
  });
  await new Promise((resolve) => mock.listen(0, "127.0.0.1", resolve));
  const address = "http://127.0.0.1:" + mock.address().port;
  try {
    await ctx.route(/^https?:/, (route) =>
      route.request().url() === address + "/"
        ? route.continue()
        : route.request().url() === "https://reading.test/"
          ? route.fulfill({
              contentType: "text/html; charset=utf-8",
              body: fs.readFileSync(v4 ? "artifacts/try4.html" : "try.html", "utf8"),
            })
          : route.abort(),
    );

    const worker =
      ctx.serviceWorkers()[0] || (await ctx.waitForEvent("serviceworker"));
    const settings = await ctx.newPage();
    settings.on("pageerror", (e) => console.error(e.message));
    settings.on("console", (m) => {
      if (m.type() === "error") console.log(m.text().slice(0, 500));
    });
    await settings.goto(new URL("/settings.html", worker.url()).href);
    for (const other of ctx.pages())
      if (other !== settings) await other.close();
    const lang = settings.locator("#language-select");
    await lang.selectOption("ur");
    await settings.locator("#recommended-settings-apply-button").click();
    await settings.waitForTimeout(500);
    console.log(
      "language",
      await lang.inputValue(),
      await settings
        .locator('[data-setting="scanning.scanResolution"]')
        .inputValue(),
    );
    await settings.waitForSelector("#dictionary-install-count", {
      state: "attached",
    });
    await settings.waitForTimeout(1200);
    await settings
      .locator("#dictionary-import-file-input")
      .setInputFiles(v4 ? "artifacts/Urdu-Reader-4.zip" : "artifacts/Urdu-Reader-3.zip");
    await expect(settings.locator("#dictionary-install-count")).toHaveText(
      "1",
      { timeout: 60000 },
    );
    await settings.waitForTimeout(700);
    if (
      (await settings.locator("#dictionary-enabled-count").innerText()) === "0"
    ) {
      console.log("enabling manually");
      await settings
        .locator(".dictionary-enabled")
        .first()
        .evaluate((el) => el.click());
    }
    await expect(settings.locator("#dictionary-enabled-count")).toHaveText("1");
    await settings.reload();
    await expect(lang).toHaveValue("ur");
    await expect(
      settings.locator('[data-setting="scanning.scanResolution"]'),
    ).toHaveValue("word");
    await expect(
      settings.locator('[data-setting="translation.searchResolution"]'),
    ).toHaveValue("word");
    console.log(
      "imported",
      await settings.evaluate(() => navigator.userAgent),
      ext,
    );
    const server = settings.locator('[data-setting="anki.server"]');
    await server.evaluate((el, address) => {
      el.value = address;
      el.dispatchEvent(new Event("change", { bubbles: true }));
    }, address);
    await settings.waitForTimeout(400);
    await settings.reload();
    await expect(server).toHaveValue(address);
    await settings
      .locator(".toggle", {
        has: settings.locator('[data-setting="anki.enable"]'),
      })
      .click();
    await expect(settings.locator("#anki-error-message")).toHaveText(
      "Connected",
    );
    await settings.locator('[data-modal-action="show,anki-cards"]').click();
    await settings.locator("select.anki-card-deck").selectOption("Sandbox");
    await settings.locator("select.anki-card-model").selectOption("Urdu");
    for (const [k, v] of Object.entries(fields)) {
      const el = settings.locator(
        '[data-setting="anki.cardFormats[0].fields.' + k + '.value"]',
      );
      await el.fill(v);
      await el.blur();
    }
    await settings
      .locator(
        "#anki-cards-modal > div > div.modal-footer > button:nth-child(2)",
      )
      .click();
    console.log("mock ready");
    const page = await ctx.newPage();
    page.on("console", (m) => {
      if (m.type() === "error") console.log(m.text().slice(0, 380));
    });
    await page.goto("https://reading.test/");
    await page.bringToFront();
    await page.waitForTimeout(650);
    const checks = [
      ["كتاب", "کتاب", "یہ كتاب میری ہے۔", "book"],
      ["کِتَابوں", "کتاب", "وہ کِتَابوں پر لکھتا ہے۔", "book"],
      ["کتابوں", "کتاب", "وہ کتابوں کا مطالعہ کرتا ہے۔", "book"],
      ["کتاب", "کتاب"],
      ["کـتاب", "کتاب"],
      ["کریں", "کرنا", "براہ کرم یہ کام کریں۔", "to do"],
      ["کیا", "کرنا"],
      ["پڑھتی", "پڑھنا"],
      ["گئی", "جانا"],
      ["ممالک", "ملک", null, "country"],
      ["انتخابات", "انتخاب", null, "election"],
      ["میچ", "میچ", null, "sports match"],
      ["پولیس", "پولیس", null, "police force"],
      ["نکل", "نکلنا", null, "come out"],
      ["بچوں", "بچہ", null, "child"],
      ["اچھی", "اچھا", null, "good"],
    ];
    if (v4) checks.push(
      ["ایمبولنس", "ایمبولنس", null, "ambulance"],
      ["تبدیلیوں", "تبدیلی", null, "change"],
      ["نمائندوں", "نمائندہ", null, "representative"],
      ["تفتیش", "تفتیش", null, "investigation"],
      ["گیگابائٹ", "گیگابائٹ", null, "gigabyte"],
      ["مصنوعی", "مصنوعی ذہانت", null, "artificial intelligence"],
    );
    const results = [];
    for (const [word, lemma, sentence, gloss] of checks) {
      const loc = page
        .locator("b")
        .filter({ hasText: new RegExp("^" + word + "$") });
      await loc.evaluate((el) => el.scrollIntoView({ block: "center" }));
      const box = await loc.boundingBox();
      await page.keyboard.down("Shift");
      await page.mouse.move(box.x + box.width * 0.52, box.y + box.height / 2);
      const surface =
        word === "مصنوعی" ? "مصنوعی ذہانت" : word === "پڑھتی" ? "پڑھتی ہے" : word === "گئی" ? "گئی ہیں" : word;
      await expect
        .poll(() => page.evaluate(() => getSelection().toString()))
        .toBe(surface);
      const popup = () =>
        page.frames().find((f) => f.url().includes("popup.html"));
      await expect.poll(() => !!popup()).toBe(true);
      const frame = popup();
      const heads = frame.locator(".headword-term");
      await expect.poll(() => heads.allTextContents()).toContain(lemma);
      if (word === "کیا")
        await expect.poll(() => heads.allTextContents()).toContain("کیا");
      if (gloss) await expect(heads.first()).toHaveText(lemma);
      if (gloss)
        await expect(frame.locator(".definition-list").first()).toContainText(
          gloss,
        );
      if (word === "كتاب" || word === "کریں")
        await page.screenshot({
          path: v4 ? "reports/v4-" + word + ".png" : word === "كتاب" ? "reports/v3-kaf.png" : "reports/v3-verb.png",
        });
      results.push({ word, surface, heads: await heads.allTextContents() });
      console.log(results.at(-1));
      await page.keyboard.up("Shift");
      if (sentence) {
        const n = notes.length;
        await frame
          .locator('[data-action="save-note"][data-card-format-index="0"]')
          .first()
          .click();
        await expect.poll(() => notes.length).toBe(n + 1);
        const note = notes.at(-1);
        console.log(note.Sentence, note.Surface, note.Word);
        expect(note.Sentence).toBe(sentence);
        expect(note.Surface).toBe(surface);
        expect(note.Word).toBe(lemma);
        expect(note.Meaning).toContain(gloss);
        expect(note.Before + surface + note.After).toBe(sentence);
      }
      await page.keyboard.press("Escape");
      await page.mouse.move(10, 10);
      await page.waitForTimeout(300);
    }
    fs.writeFileSync(
      v4 ? "reports/v4-browser.json" : "reports/v3-browser.json",
      JSON.stringify({ results, notes }, null, 2),
    );
    console.log("PASS", results.length, "hovers", notes.length, "mock notes");
  } finally {
    mock.close();
    await ctx.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
