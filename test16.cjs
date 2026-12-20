const { chromium } = require("../yomitan/node_modules/playwright"),
  { expect } = require("../yomitan/node_modules/@playwright/test");
const { serve, attach } = require("./serve16.cjs"),
  fs = require("node:fs");
(async () => {
  const b = await chromium.launch({ channel: "chromium", headless: true });
  const dir = fs.mkdtempSync("reports/m16/test-");
  try {
    for (const profile of ["local", "web"]) {
      const site = await serve(profile, 0);
      try {
        const p = await b.newPage({ viewport: { width: 1280, height: 850 } });
        const errors = [],
          requests = [];
        p.on("pageerror", (e) => {
          console.error(e.message);
          errors.push(e.message);
        });
        p.on("request", (r) => requests.push(r.url()));
        p.setDefaultTimeout(15000);
        if (profile === "local")
          await attach(p, site, dir, async (d) => {
            if (fs.existsSync(d + "/viewport.png")) return "mock review";
            throw Error();
          });
        await p.goto(site.origin);
        await expect(p.locator("#q")).toBeEnabled({ timeout: 30000 });
        await p.screenshot({ path: "reports/m16/" + profile + ".png" });
        await expect(p.locator(".themes")).toBeVisible();
        expect(requests.some((u) => u.includes("/data/wiki-"))).toBe(false);
        await p.setViewportSize({ width: 375, height: 800 });
        await p.screenshot({ path: "reports/m16/mobile.png" });
        await p.locator(".themes [lang=ur]").first().click();
        await expect(p).toHaveTitle("کتاب · Lafz");
        await p.reload();
        await expect(p.locator("#out")).toContainText("book");
        await p.screenshot({ path: "reports/m16/word.png" });
        await p.goBack();
        await expect(p.locator(".themes")).toBeVisible();
        await p.goForward();
        await expect(p).toHaveTitle("کتاب · Lafz");
        await p.locator("#language").selectOption("ur");
        await expect(p).toHaveURL(/lang=ur/);
        await p.locator("#q").fill("main");
        await p.locator("#q").press("Enter");
        await expect(p).toHaveTitle("main · Lafz");
        await p.setViewportSize({ width: 1280, height: 820 });
        if (profile === "local") {
          await p.goto(site.origin + "/word/" + encodeURIComponent("آپ"));
          const scan = p.locator('[data-peek="platts"]');
          await scan.locator("summary").click();
          await scan
            .locator("img")
            .first()
            .evaluate((img) => {
              img.loading = "eager";
              return img.decode();
            });
          await p.goBack();
          await expect(p).toHaveTitle("main · Lafz", { timeout: 20000 });
          const report = p.locator("#reportBtn");
          await report.click();
          await expect(p.locator("#bug img")).toBeVisible();
          await p.screenshot({ path: "reports/m16/feedback.png" });
          await p.locator("#bug .cancel").click();
          expect(fs.readdirSync(dir)).toHaveLength(0);
          await p.locator("#sources").click();
          await p.locator("[data-set=wiki]").check();
          await expect(p.locator("[data-set=wiki]")).toBeEnabled();
          expect(requests.some((u) => u.includes("/data/wiki-"))).toBe(true);
          await report.click();
          await p.fill("#bug textarea", "test from sources");
          await p.click("#bug .save");
          await expect(p.locator("#bug")).toContainText("Saved locally.");
          await p.click("#bug .cancel");
          await p.click("#close");
          await report.click();
          await p.fill("#bug textarea", "test send");
          await p.click("#bug .send");
          await expect(p.locator("#bug")).toContainText("mock review");
          const dirs = fs.readdirSync(dir);
          expect(dirs).toHaveLength(2);
          const record = JSON.parse(
            fs.readFileSync(dir + "/" + dirs[0] + "/report.json"),
          );
          expect(record.info.sourcePanel).toBe(true);
          expect(record.info.sources.wiki).toBe(true);
          expect(record.info.query).toBe("main");
        } else await expect(p.locator("#reportBtn")).toHaveCount(0);
        expect(
          (await p.request.get(site.origin + "/raw/platts15.tsv")).status(),
        ).toBe(404);
        if (profile === "local") await p.click("#bug .cancel");
        await p.click("#sent");
        await p.selectOption("#match-mode", "exact");
        await expect(p).toHaveURL(/match=exact/);
        await p.reload();
        await expect(p.locator("#match-mode")).toHaveValue("exact", {
          timeout: 20000,
        });
        expect(errors).toEqual([]);
        await p.close();
        console.log(profile, "PASS");
      } finally {
        site.server.close();
      }
    }
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
