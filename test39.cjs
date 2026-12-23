const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { serve } = require("./serve16.cjs");
const fs = require("node:fs");
(async () => {
  const b = await chromium.launch({ channel: "chromium" }),
    site = await serve("web", 0);
  try {
    const p = await b.newPage({ viewport: { width: 375, height: 820 } });
    const errors = [],
      remote = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("request", (r) => {
      if (!r.url().startsWith(site.origin + "/")) remote.push(r.url());
    });
    await p.goto(site.origin);
    await p.waitForSelector("#q:enabled", { timeout: 60000 });
    for (const width of [320, 375, 1280]) {
      await p.setViewportSize({ width, height: 820 });
      await p.evaluate(() => document.fonts.ready);
      expect(await p.evaluate(() => document.documentElement.scrollWidth)).toBe(
        width,
      );
      await p.screenshot({ path: "reports/m39/home-" + width + ".png" });
    }
    const creditCount = await p.evaluate(() => {
      // Compare the lazy implementation with the M38 eager index.
      const ref = new Map();
      for (const e of entries)
        if (["Reader", "Hindi"].includes(e.k))
          for (const s of e.s)
            for (const part of norm(s.g)
              .replace(/[.!?]$/, "")
              .split(/[,;]\s*/))
              add(
                ref,
                glossKey(e.l, e.w, e.p, part.replace(/^(a|an|the|to) /, "")),
                url(s.u, "Wiktionary · " + L[s.t]),
              );
      for (const t of db.tables) {
        const [en, pos, , l, w] = t;
        const before = [...(ref.get(glossKey(l, w, pos, en)) || [])];
        if (JSON.stringify(before) !== JSON.stringify(matchingSources(t)))
          throw Error("Credits differ " + w);
      }
      return db.tables.length;
    });
    await p.setViewportSize({ width: 375, height: 820 });
    await p.locator(".intro a").last().click();
    await expect(p.locator("article h1").first()).toHaveText("پھول");
    await p.locator("[data-mark]").first().click();
    await p.locator("#saved").click();
    await expect(p.locator(".savedRow")).toContainText("پھول");
    await p.locator(".unsave").click();
    await expect(p.locator(".savedRow")).toHaveCount(0);
    await p.locator("#sources").click();
    await p.locator("[data-set=history]").check();
    await p.locator("#close").click();
    const search = async (v) => {
      await p.fill("#q", v);
      await p.press("#q", "Enter");
      await expect(p).toHaveTitle(v + " · Lafz");
    };
    await p.selectOption("#language", "ur-en");
    await search("shhr");
    await expect(p.locator(".corrections")).toContainText("شہر");
    await expect(p.locator("article h1")).toHaveCount(0);
    await search("main");
    await p.selectOption("#language", "ur");
    await search("main");
    await p.click("#saved");
    await p.reload();
    await p.waitForSelector(".recent a", { timeout: 30000 });
    await p.locator('.recent a[href*="main?lang=ur-en"]').click();
    await expect(p.locator("#language")).toHaveValue("ur-en");
    await p.selectOption("#language", "ur");
    await search("dictonary");
    await expect(
      p.locator('[data-english="dictionary"]').first(),
    ).toBeVisible();
    for (const id of ["privacy", "about", "report"]) {
      await p.click("[data-info=" + id + "]");
      await expect(p.locator("#info")).toBeVisible();
      if (id === "report") {
        await p.fill("#correction", "Testing a correction");
        await expect(p.locator("#reportWord")).toHaveValue("dictonary");
      }
      await p.keyboard.press("Escape");
    }
    await search("water");
    await p.click("[data-info=report]");
    await expect(p.locator("#correction")).toHaveValue("");
    expect(remote).toEqual([]);
    expect(errors).toEqual([]);
    console.log("Beta flow and credits passed", creditCount);
  } finally {
    site.server.close();
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
