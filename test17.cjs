const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { serve } = require("./serve16.cjs");
const fs = require("node:fs");
const dir = "reports/m17/";
const { pathToFileURL } = require("node:url");
(async () => {
  const browser = await chromium.launch({
    channel: "chromium",
    headless: true,
  });
  try {
    for (const profile of ["web", "local", "file"]) {
      const site = profile === "file" ? null : await serve(profile, 0);
      const p = await browser.newPage({
        viewport: { width: 1320, height: 960 },
        offline: !site,
      });
      const errors = [],
        req = [];
      p.on("pageerror", (e) => {
        console.error(e.message);
        errors.push(e.message);
      });
      p.on("request", (r) => req.push(r.url()));
      try {
        const start = Date.now();
        await p.goto(
          site ? site.origin : pathToFileURL("artifacts/Lafz.html").href,
        );
        const q = p.locator("#q");
        await expect(q).toBeEnabled({ timeout: 60000 });
        console.log(profile, "home ms", Date.now() - start);
        const search = async (w) => {
          const start = Date.now();
          await q.fill(w);
          await q.press("Enter");
          await expect(p).toHaveTitle(w + " · Lafz");
          await p.evaluate(() => document.fonts.ready);
          console.log(w, Date.now() - start);
        };
        await p.keyboard.press("/");
        await expect(q).toBeFocused();
        await q.fill("wat");
        await q.press("ArrowUp");
        await expect(
          p.locator("#suggest [role=option]").last(),
        ).toHaveAttribute("aria-selected", "true");
        await q.press("Escape");
        await expect(q).toHaveAttribute("aria-expanded", "false");
        await search("پھول");
        if (profile === "web") await p.screenshot({ path: dir + "flower.png" });
        expect(req.filter((x) => x.includes("/data/notes"))).toHaveLength(0);
        const notes = p.locator("details.notes").first();
        await notes.locator("summary").click();
        await expect(notes).toContainText("IPA");
        await expect(notes).toContainText("Word origin");
        if (site)
          expect(req.filter((x) => x.includes("/data/notes"))).toHaveLength(1);
        if (profile === "web")
          await notes.screenshot({ path: dir + "origin.png" });
        await search("کتاب");
        await expect(p.locator(".recent")).toHaveCount(0);
        const settings = async (name) => {
          await p.click("#sources");
          await p.locator("[data-set=" + name + "]").click();
          await p.click("#close");
        };
        await settings("naskh");
        await expect(p.locator("html")).toHaveClass("naskh");
        await settings("history");
        await search("کرنا");
        await expect(p.locator(".paradigm")).not.toHaveCount(0);
        await expect(p.locator("#out")).toContainText("Past habitual");
        await p.locator(".brand").click();
        await expect(p.locator(".recent")).toContainText("کرنا");
        await p.reload();
        await expect(p.locator(".recent")).toContainText("کرنا", {
          timeout: 40000,
        });
        await expect(p.locator("html")).toHaveClass("naskh");
        await p.click("[data-forget]");
        await expect(p.locator(".recent")).toHaveCount(0);
        await settings("history");
        await settings("naskh");
        await search("پھولل");
        await expect(p.locator("#out")).toContainText("Check the spelling");
        await expect(p.locator("#out [data-word=پھول]").first()).toBeVisible();
        await p.setViewportSize({ width: 375, height: 810 });
        for (const w of ["पढ़ना", "کتاب", "خیال", "आम", "main", "پھول"]) {
          await search(w);
          if (w === "पढ़ना") {
            await expect(p.locator("#out")).toContainText("Simple future");
            await p.locator("#reading").getByText("Inflections").click();
          }
          expect(await p.evaluate(() => document.body.scrollWidth)).toBe(375);
          if (profile === "local")
            await p.screenshot({ path: dir + w + ".png" });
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
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
