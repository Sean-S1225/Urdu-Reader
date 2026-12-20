const { chromium } = require("../../yomitan/node_modules/playwright");
const { pathToFileURL } = require("node:url");
const fs = require("node:fs");
const assert = require("node:assert/strict");
(async () => {
  const browser = await chromium.launch({
    channel: "chrome",
    headless: true,
    args: [
      "--disable-background-networking",
      "--disable-sync",
      "--disable-extensions",
    ],
  });
  try {
    const p = await browser.newPage({
      offline: true,
      viewport: { width: 1280, height: 990 },
    });
    const problems = [];
    p.on("pageerror", (e) => problems.push(e.message));
    p.on("request", (r) => {
      if (!r.url().startsWith("file:")) problems.push(r.url());
    });
    const dir = "reports/p19/";
    await p.goto(pathToFileURL(dir + "compare.html").href + "#t3-2");
    assert.equal(await p.locator("#pick option").count(), 37);
    assert.equal(await p.locator("#pick").inputValue(), "t3-2");
    for (const id of ["t3-2", "v4-1", "v5-2", "t6-2", "v6-1"]) {
      await p.selectOption("#pick", id);
      await p.locator("#image").evaluate((img) => img.decode());
      await p.screenshot({
        path: dir + id + "-comparison.png",
        fullPage: true,
      });
    }
    await p.click("summary");
    assert.equal(await p.locator("#context tr").count(), 6);
    await p.fill("#notes", "local test");
    await p.click("#next");
    await p.click("#prev");
    assert.equal(await p.locator("#notes").inputValue(), "local test");
    const dl = p.waitForEvent("download");
    await p.click("#export");
    assert.equal(
      JSON.parse(fs.readFileSync(await (await dl).path()))["v6-1"].text,
      "local test",
    );
    await p.selectOption("#scope", "1");
    assert.equal(await p.locator("#pick option").count(), 14);
    await p.selectOption("#scope", "2");
    assert.equal(await p.locator("#pick option").count(), 16);
    await p.click("#hide");
    assert.equal(await p.locator("#answers").isVisible(), false);
    await p.setViewportSize({ width: 385, height: 810 });
    await p.click("#zoom");
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    assert.deepEqual(problems, []);
    console.log(
      "37 comparisons, filters, scan zoom, portable notes and offline access passed",
    );
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
