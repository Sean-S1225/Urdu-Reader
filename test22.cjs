const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { pathToFileURL } = require("node:url");
const { serve } = require("./serve16.cjs");
const dir = "reports/m22/";
require("node:fs").mkdirSync(dir, { recursive: true });
(async () => {
  const browser = await chromium.launch({
    channel: "chromium",
    headless: true,
  });
  try {
    for (const profile of ["file", "web", "local"]) {
      const site = profile === "file" ? null : await serve(profile, 0);
      const p = await browser.newPage({
        offline: !site,
        viewport: { width: 1280, height: 920 },
      });
      const errors = [];
      p.on("pageerror", (err) => {
        console.error(err);
        errors.push(err.message);
      });
      p.setDefaultTimeout(8000);
      try {
        await p.goto(
          site ? site.origin : pathToFileURL("artifacts/Lafz.html").href,
        );
        const q = p.locator("#q"),
          out = p.locator("#out"),
          lang = p.locator("#language");
        await expect(q).toBeEnabled({ timeout: 45000 });
        const search = async (w) => {
          await q.fill(w);
          await q.press("Enter");
          await expect(p).toHaveTitle(w + " · Lafz");
          await p.evaluate(() => document.fonts.ready);
        };
        const choose = async (value) => {
          await lang.selectOption(value);
          await p.waitForFunction(
            (v) =>
              document.getElementById("language").value === v &&
              (!v || location.href.includes("lang=" + v)),
            value,
          );
        };
        const width = async (w) => {
          await p.setViewportSize({ width: w, height: w < 600 ? 850 : 920 });
          expect(
            await p.evaluate(() => document.documentElement.scrollWidth),
          ).toBe(w);
        };
        const picture = async (file) => {
          if (profile === "file")
            await p.screenshot({ path: dir + file + ".png" });
        };
        await search("خیال");
        for (const view of ["compact", "reference", "modern", "study"]) {
          await p.click('[data-layout="' + view + '"]');
          await width(1280);
          await picture(view);
          await width(375);
          await picture(view + "-phone");
          await width(320);
        }
        await p.click('[data-layout="modern"]');
        await width(1280);
        await search("اَزادی");
        await expect(out.locator("article h1").first()).toHaveText("آزادی");
        expect(
          await q.evaluate((el) => getComputedStyle(el).fontFamily),
        ).toContain("LafzUr");
        await search("مےں");
        await expect(out.locator("article h1").first()).toHaveText("میں");
        await search("فہرست");
        await p.click("#sent");
        await expect(out).toContainText("examples for فہرست");
        await p.click("#word");
        await expect(q).toHaveValue("فہرست");
        await expect(out.locator("h1").first()).toHaveText("فہرست");
        if (profile !== "web") {
          await p.locator("[data-check]").first().click();
          await expect(out.locator(".spot mark").first()).toHaveText("فہرست");
          await picture("list");
        }
        await search("फेहरिस्त");
        await expect(out).toContainText("catalogue");
        if (profile !== "web") {
          await p.locator("[data-check]").first().click();
          await expect(out.locator(".spot mark").first()).toHaveText(
            "फेहरिस्त",
          );
          await expect(out.locator(".spot").first()).toContainText(
            "without nukta",
          );
        }
        await search("phool");
        await expect(out.locator("h1").first()).toHaveText(/پھول|फूल/);
        await search("main");
        await expect(out).toContainText("English lookup");
        await choose("ur-en");
        for (const [key, head] of Object.entries({
          main: "میں",
          phul: "پھول",
          fihrist: "فہرست",
          fehrist: "فہرست",
          "likhta hoon": "لکھنا",
          phuul: "پھول",
          phool: "پھول",
          pul: "پل",
          khayal: "خیال",
          kheyal: "خیال",
          xayal: "خیال",
          kitab: "کتاب",
          kitaab: "کتاب",
          kitaabain: "کتاب",
          azadi: "آزادی",
          parhna: "پڑھنا",
        })) {
          await search(key);
          await expect(out.locator("article h1").first(), key).toHaveText(head);
          if (key === "pul") {
            await expect(out.locator(".alternates")).toContainText("پھول");
            await picture("pul");
          }
        }
        await search("phool");
        await choose("ur-hi");
        await expect(out.locator(".cross")).toContainText("फूल");
        await p.click("#swap");
        await expect(lang).toHaveValue("hi-ur");
        await expect(q).toHaveValue("फूल");
        await expect(out.locator(".cross")).toContainText("پھول");
        await choose("hi-en");
        await search("main");
        await expect(out.locator("h1").first()).toHaveText("मैं");
        await search("phool");
        await expect(out.locator("h1").first()).toHaveText("फूल");
        await choose("ur");
        await search("main");
        await expect(out.locator("article")).toHaveCount(0);
        await choose("hi");
        await expect(out).toContainText("मुख्य");
        await search("کتاب");
        await expect(lang).toHaveValue("ur-en");
        await search("kitaben");
        await p.reload();
        await expect(out.locator("h1").first()).toHaveText("کتاب", {
          timeout: 40000,
        });
        await expect(lang).toHaveValue("ur-en");
        for (const view of ["compact", "study", "reference", "modern"]) {
          await p.click('[data-layout="' + view + '"]');
          for (const word of [
            "پڑھنا",
            "फ़ेहरिस्त",
            "آم",
            "आम",
            "پھول",
            "فہرست",
            "کتابوں",
          ]) {
            await search(word);
            await width(375);
          }
        }
        expect(errors).toEqual([]);
        console.log(profile, "PASS");
      } finally {
        await p.close();
        site?.server.close();
      }
    }
  } finally {
    await browser.close();
  }
})();
