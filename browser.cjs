const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const path = require("node:path"),
  fs = require("node:fs");
const english = process.argv.includes("--en");
const tables = english || process.argv.includes("--supplement");
const companions = process.argv.includes("--companions");
const extended = process.argv.includes("--extended");
const nextReaders = process.argv.includes("--next");
const hindi = process.argv.includes("--hi");
const model = english ? "English" : hindi ? "Hindi" : "Urdu";
const language = english ? "en" : hindi ? "hi" : "ur";
const v4 = process.argv.includes("--v4");
const v6 = process.argv.some((x) => x.startsWith("--v6="));
const edition = process.argv.find((x) => /^--v[56]=/.test(x))?.split("=")[1];
const community = v6 && edition === "community";
const packs = community
  ? ["Reader", "Editorial"]
  : edition === "all"
    ? ["Reader", "Terminology", "Editorial"]
    : edition
      ? [edition]
      : [];
const ext = path.resolve(
  process.argv.slice(2).find((arg) => !arg.startsWith("--")) ||
    "../yomitan/ext",
);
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
      modelNames: [model],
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
              body: fs.readFileSync(
                tables
                  ? "english.html"
                  : companions
                    ? "companions.html"
                    : extended
                      ? "extended.html"
                      : hindi
                        ? "hindi.html"
                        : edition
                          ? v6
                            ? "try6.html"
                            : "try5.html"
                          : v4
                            ? "artifacts/try4.html"
                            : "try.html",
                "utf8",
              ),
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
    await lang.selectOption(language);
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
    const archives = hindi
      ? ["artifacts/Hindi-Reader-1.zip"]
      : edition
        ? packs.map(
            (pack) =>
              "artifacts/Urdu-" +
              pack +
              (v6 && pack !== "Terminology" ? "-6.zip" : "-5.zip"),
          )
        : [v4 ? "artifacts/Urdu-Reader-4.zip" : "artifacts/Urdu-Reader-3.zip"];
    if (community)
      archives.splice(
        1,
        1,
        "artifacts/community/Urdu-Selected-Concepts-1.zip",
        "artifacts/community/Urdu-Editorial-Community-6.zip",
        "artifacts/english/Urdu-Table-Supplement-2.zip",
      );
    if (extended)
      archives.push("artifacts/Hindustani-Extended-" + model + "-1.zip");
    if (companions) {
      archives.splice(
        0,
        archives.length,
        hindi ? "artifacts/Hindi-Reader-1.zip" : "artifacts/Urdu-Reader-5.zip",
        "artifacts/companions/" + model + "-Examples-1.zip",
        "artifacts/community/" + model + "-Concepts-1.zip",
      );
      if (hindi) archives.push("artifacts/companions/Hindi-Reverse-1.zip");
    }
    if (tables) {
      archives.splice(
        0,
        archives.length,
        ...(english
          ? [
              "artifacts/english/English-Urdu-Tables-1.zip",
              "artifacts/english/English-Hindi-Tables-1.zip",
              "artifacts/english/English-Hindi-FreeDict-1.zip",
              "artifacts/community/English-Urdu-Concepts-1.zip",
              "artifacts/community/English-Hindi-Concepts-1.zip",
            ]
          : [
              hindi
                ? "artifacts/Hindi-Reader-1.zip"
                : "artifacts/Urdu-Reader-5.zip",
              "artifacts/english/" + model + "-Table-Supplement-1.zip",
            ]),
      );
    }
    const frequencies = process.argv.includes("--freq");
    if (frequencies)
      archives.push(
        "artifacts/frequency/" + model + "-Wikipedia-Frequency-1.zip",
        "artifacts/community/" + model + "-News-Frequency-1.zip",
      );
    const m18 = process.argv.includes("--m18");
    if (nextReaders) {
      if (hindi) archives.splice(0, 1, "artifacts/Hindi-Reader-2.zip");
      else if (v6 && edition === "Reader")
        archives.splice(
          0,
          1,
          "artifacts/Urdu-Reader-7.zip",
          m18
            ? "artifacts/community/Urdu-Selected-Links-2.zip"
            : "artifacts/community/Urdu-Selected-Links-1.zip",
          "artifacts/community/Urdu-Phrase-Links-" +
            (m18 || process.argv.includes("--m15") ? "2" : "1") +
            ".zip",
        );
      else throw new Error("Combine --next with --hi or --v6=Reader");
    }
    if ((m18 || process.argv.includes("--m15")) && !hindi)
      archives.push(
        m18
          ? "artifacts/community/Urdu-in-Urdu-2.zip"
          : "artifacts/community/Urdu-in-Urdu-1.zip",
      );
    for (const [i, archive] of archives.entries()) {
      await settings
        .locator("#dictionary-import-file-input")
        .setInputFiles(archive);
      await expect(settings.locator("#dictionary-install-count")).toHaveText(
        String(i + 1),
        { timeout: 90000 },
      );
      await settings.waitForTimeout(700);
      for (const toggle of await settings
        .locator(".dictionary-enabled")
        .all()) {
        if (!(await toggle.isChecked()))
          await toggle.evaluate((el) => el.click());
      }
      await expect(settings.locator("#dictionary-enabled-count")).toHaveText(
        String(i + 1),
      );
    }
    await settings.reload();
    await expect(lang).toHaveValue(language);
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
    await settings.locator("select.anki-card-model").selectOption(model);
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
    if (edition) {
      checks.splice(11, 3);
      if (!packs.includes("Reader")) checks.length = 0;
      else
        checks.push(
          ["ودیالیہ", "ودیالیہ", "اس ودیالیہ میں بہت سے بچے ہیں۔", "school"],
          ["ودیالے", "ودیالے", null, "school"],
          ["گیند", "گیند باز", "یہ گیند باز بہت اچھا ہے۔", "bowler"],
          ["شکشا", "شکشا", null, "education"],
          ["آم", "آم"],
          ["عام", "عام", null, "common"],
          ["بڑا", "بڑا"],
        );
      if (packs.includes("Terminology"))
        checks.push(
          ["ایمبولنس", "ایمبولنس", null, "ambulance"],
          ["گیگابائٹ", "گیگابائٹ", null, "gigabyte"],
        );
      if (v6 && packs.includes("Reader"))
        checks.push(
          ["پولیس", "پولیس", null, "law enforcement agency"],
          ["میچ", "میچ", null, "sporting event"],
          ["مصنوعی", "مصنوعی ذہانت", null, "artificial intelligence"],
        );
      if (v6 && packs.includes("Editorial"))
        checks.push(["تبدیلیوں", "تبدیلی", null, "change"]);
      if (community)
        checks.push(
          ["کوچ", "کوچ", null, "training an athlete"],
          ["ڈکشنری", "ڈکشنری", null, "dictionary"],
        );
      if (!v6 && packs.includes("Editorial"))
        checks.push(
          ["پولیس", "پولیس", null, "police force"],
          ["میچ", "میچ", null, "sports match"],
          ["تبدیلیوں", "تبدیلی", null, "change"],
          ["مصنوعی", "مصنوعی ذہانت", null, "artificial intelligence"],
        );
    }
    if (v4)
      checks.push(
        ["ایمبولنس", "ایمبولنس", null, "ambulance"],
        ["تبدیلیوں", "تبدیلی", null, "change"],
        ["نمائندوں", "نمائندہ", null, "representative"],
        ["تفتیش", "تفتیش", null, "investigation"],
        ["گیگابائٹ", "گیگابائٹ", null, "gigabyte"],
        ["مصنوعی", "مصنوعی ذہانت", null, "artificial intelligence"],
      );
    if (hindi)
      checks.splice(
        0,
        checks.length,
        ["किताब", "किताब", null, "book"],
        ["किताबों", "किताब", "इन किताबों को पढ़ो।", "book"],
        ["लड़कियाँ", "लड़की", null, "girl"],
        ["लड़कियों", "लड़की", null, "girl"],
        ["लड़का", "लड़का", null, "boy"],
        ["लड़का", "लड़का", "वह लड़का घर गया।", "boy"],
        ["शक्‍ति", "शक्ति", "उसकी शक्‍ति बढ़ी।", "power"],
        ["अच्छी", "अच्छा", null, "good"],
        ["पढ़ती", "पढ़ना", null, "to read"],
        ["करें", "करना", "कृपया यह काम करें।", "to do"],
        ["किया", "करना", null, "to do"],
        ["छात्रों", "छात्र", "सभी छात्रों को बुलाओ॥", "student"],
        ["आम", "आम"],
        ["विद्यालय", "विद्यालय", null, "school"],
        ["ख़याल", "ख़याल रखना", "अपना ख़याल रखना।", "take care"],
      );
    if (hindi)
      checks.push(
        ["योजनाएं", "योजना", null, "plan"],
        ["लड़कियां", "लड़की", null, "girl"],
        ["बताए", "बताना", null, "to tell"],
      );
    const results = [];
    if (extended)
      checks.splice(
        0,
        checks.length,
        ...(hindi
          ? [
              [
                "तौहीद",
                "तौहीद",
                "यह तौहीद है।",
                "monotheism",
                "Generated Hindi spelling · توحید",
              ],
              [
                "मेयार",
                "मेयार",
                null,
                "standard",
                "Explicit Hindi spelling · معیار",
              ],
              ["आम", "आम"],
            ]
          : [
              [
                "چیتاونی",
                "چیتاونی",
                "اس نے چیتاونی دی۔",
                "warning",
                "Generated Urdu spelling · चेतावनी",
              ],
              ["شلبھ", "شلبھ", null, "locust", "Generated Urdu spelling · शलभ"],
              ["آم", "آم"],
            ]),
      );
    if (companions)
      checks.splice(
        0,
        checks.length,
        ...(hindi
          ? [
              [
                "किताब",
                "किताब",
                "यह मेरी किताब है।",
                "I am writing a book.",
                "Usage ·",
              ],
              ["आम", "आम", null, "mango", "IndoWordNet 3462"],
              ["अंकसूची", "अंकसूची", null, "scoresheet", "FreeDict EN"],
            ]
          : [
              [
                "خیال",
                "خیال",
                "یہ میرا خیال ہے۔",
                "What do you think?",
                "Usage ·",
              ],
              ["آم", "آم", null, "mango", "IndoWordNet 3462"],
            ]),
      );
    if (tables)
      checks.splice(
        0,
        checks.length,
        ...(english
          ? [
              [
                "mango",
                "mango",
                "I ate a mango.",
                "آم",
                "English translation table",
              ],
              ["book", "book", null, "किताब"],
              ["water", "water", null, "पानी"],
            ]
          : hindi
            ? [
                [
                  "डिक्शनरी",
                  "डिक्शनरी",
                  null,
                  "dictionary",
                  "English translation table",
                ],
              ]
            : [
                [
                  "ڈکشنری",
                  "ڈکشنری",
                  null,
                  "dictionary",
                  "English translation table",
                ],
              ]),
      );
    if (nextReaders) {
      const additional = hindi
        ? [
            ["मुलाकात", "मुलाक़ात"],
            ["गिरफ्तार", "गिरफ़्तार"],
          ]
        : [
            ["خوشبوئیں", "خوشبو"],
            ["کیجیے", "کرنا"],
            ["دستیاب", "دستیاب", null, "available"],
            ["ردعمل", "ردعمل", null, "reaction"],
            ["صورتحال", "صورت حال"],
            ["وعدہ", "وعدہ کرنا"],
          ];
      if ((m18 || process.argv.includes("--m15")) && !hindi)
        additional.push(["آنکنا", "آنکنا"]);
      if (m18 && !hindi)
        additional.push(
          ["عدالتی", "عدالتی", null, "judicial"],
          ["سنجیدگی", "سنجیدگی", null, "seriousness"],
          ["حکایت", "حکایت", null, "کہانی"],
        );
      await page.evaluate(
        (words) => {
          for (const w of words) {
            const el = document.createElement("b");
            el.textContent = w;
            document.body.append(
              el,
              w === "وعدہ" ? " کرنا" : "",
              document.createElement("br"),
            );
          }
        },
        additional.map((r) => r[0]),
      );
      checks.push(...additional);
    }
    for (const [word, lemma, sentence, gloss, provenance] of checks) {
      const loc = page
        .locator("b")
        .filter({ hasText: new RegExp("^" + word + "$") });
      await loc.evaluate((el) => el.scrollIntoView({ block: "center" }));
      const box = await loc.boundingBox();
      await page.keyboard.down("Shift");
      await page.mouse.move(box.x + box.width * 0.52, box.y + box.height / 2);
      const surface =
        word === "وعدہ"
          ? "وعدہ کرنا"
          : word === "ख़याल"
            ? "ख़याल रखना"
            : word === "گیند"
              ? "گیند باز"
              : word === "مصنوعی"
                ? "مصنوعی ذہانت"
                : word === "پڑھتی"
                  ? "پڑھتی ہے"
                  : word === "گئی"
                    ? "گئی ہیں"
                    : word;
      await expect
        .poll(() => page.evaluate(() => getSelection().toString()))
        .toBe(surface);
      const popup = () =>
        page.frames().find((f) => f.url().includes("popup.html"));
      await expect.poll(() => !!popup()).toBe(true);
      const frame = popup();
      const heads = frame.locator(".headword-term");
      await expect.poll(() => heads.allTextContents()).toContain(lemma);
      if (frequencies && ["کتاب", "किताब"].includes(word)) {
        const ranks = frame.locator(".frequency-item");
        await expect(ranks.first()).toBeAttached();
        const values = await ranks.allTextContents();
        console.log("FREQUENCY", values);
        for (const corpus of ["Wikipedia", "News"])
          expect(values.some((v) => v.includes(corpus) && /\d/.test(v))).toBe(
            true,
          );
      }
      if (word === "آنکنا")
        await expect(frame.locator(".definition-list").first()).toContainText(
          "تخمینہ",
        );
      if (word === "وعدہ")
        await expect(frame.locator(".definition-list").first()).toContainText(
          "promise",
        );
      if (word === "کیا")
        await expect.poll(() => heads.allTextContents()).toContain("کیا");
      if (gloss) await expect(heads.first()).toHaveText(lemma);
      if (gloss)
        await expect(frame.locator(".definition-list").first()).toContainText(
          gloss,
        );
      if (tables) {
        const defs = frame.locator(".definition-list").first();
        await expect(defs).toContainText("English translation table");
        if (word === "mango") {
          for (const str of ["आम", "FreeDict", "IndoWordNet"])
            await expect(defs).toContainText(str);
          await expect(defs).not.toContainText("عام");
        }
        await page.screenshot({ path: "reports/english/" + word + ".png" });
      }
      if (edition) {
        const definitions = frame.locator(".definition-list");
        const text = (await definitions.allTextContents()).join(" ");
        if (!packs.includes("Editorial"))
          expect(text).not.toContain("AI-assisted");
        if (word === "بڑا")
          expect(text.includes("elder, older")).toBe(
            packs.includes("Editorial"),
          );
        if (word === "آم") {
          expect(text).toContain("mango");
          expect(text).not.toContain("ordinary");
        }
        if (word === "ودیالیہ") {
          expect(text).toContain("विद्यालय");
          expect(text).toContain("Wiktionary · Hindi");
        }
        if (community && ["کوچ", "تبدیلیوں"].includes(word)) {
          expect(text).toContain("IndoWordNet");
          expect(text).not.toContain("AI-assisted");
        }
        if (word === "پولیس") {
          expect(text.includes("AI-assisted")).toBe(!v6);
          if (v6)
            expect(text).toContain("Wiktionary · English translation table");
        }
        if (word === "ایمبولنس") expect(text).toContain("CLDR");
      }
      if (companions) {
        const defs = frame.locator(".definition-list").first();
        await expect(defs).toContainText(provenance);
        if (word === "آم") await expect(defs).not.toContainText("ordinary");
        if (word === "आम") await expect(defs).toContainText("ordinary");
        await page.screenshot({ path: "reports/companions/" + word + ".png" });
      }
      if (extended) {
        const defs = frame.locator(".definition-list").first();
        if (provenance) {
          await expect(defs).toContainText(provenance);
          await expect(defs).toContainText(
            "Wiktionary · " + (hindi ? "Urdu" : "Hindi"),
          );
          await page.screenshot({ path: "reports/extended/" + word + ".png" });
        } else await expect(defs).not.toContainText("Generated");
      }
      if (hindi && !provenance) {
        const defs = (
          await frame.locator(".definition-list").allTextContents()
        ).join(" ");
        expect(defs).toContain("Wiktionary · Hindi");
        if (word === "आम")
          for (const term of ["mango", "common", "آم", "عام"])
            expect(defs).toContain(term);
        if (!extended && ["आम", "ख़याल", "लड़का"].includes(word))
          await page.screenshot({ path: "reports/hindi/" + word + ".png" });
      }
      if (word === "كتاب" || word === "کریں" || word === "گیند")
        await page.screenshot({
          path: edition
            ? (ext.endsWith("chrome-hindi-test")
                ? "reports/hindi/"
                : "reports/reader5/") +
              (v6 ? "6-" : "") +
              edition +
              "-" +
              word +
              ".png"
            : v4
              ? "reports/v4-" + word + ".png"
              : word === "كتاب"
                ? "reports/v3-kaf.png"
                : "reports/v3-verb.png",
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
        if (provenance) expect(note.Meaning).toContain(provenance);
        expect(note.Before + surface + note.After).toBe(sentence);
      }
      await page.keyboard.press("Escape");
      await page.mouse.move(10, 10);
      await page.waitForTimeout(300);
    }
    fs.writeFileSync(
      tables
        ? "reports/english/" + language + ".json"
        : companions
          ? "reports/companions/" + language + ".json"
          : extended
            ? "reports/extended/" + language + ".json"
            : hindi
              ? "reports/hindi/browser.json"
              : edition
                ? (ext.endsWith("chrome-hindi-test")
                    ? "reports/hindi/browser-"
                    : "reports/reader5/browser-") +
                  (v6 ? "6-" : "") +
                  edition +
                  ".json"
                : v4
                  ? "reports/v4-browser.json"
                  : "reports/v3-browser.json",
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
