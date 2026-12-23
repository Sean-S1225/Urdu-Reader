const { chromium } = require("../yomitan/node_modules/playwright");
const { pathToFileURL } = require("node:url");
const assert = require("node:assert/strict");
(async () => {
  const b = await chromium.launch({ channel: "chromium" });
  try {
    const p = await b.newPage();
    const errors = [];
    p.on("pageerror", (err) => errors.push(err.message));
    await p.goto(pathToFileURL("reports/m39/Platts-review.html").href);
    for (const label of [
      "Flagged",
      "Disagreement",
      "Illegible",
      "Column end",
      "Continuation",
      "All",
    ]) {
      await p.selectOption("#filter", { label });
      await p.locator("canvas[width]").first().waitFor({timeout:5000});
      console.log(label, await p.locator("#status").textContent());
      await p.click("#next");
      assert.match(await p.locator("#status").textContent(), /^2 /);
    }
    await p.selectOption("#filter", { label: "Disagreement" });
    await p.locator("canvas[width]").first().waitFor({timeout:5000});
    await p.screenshot({ path: "reports/m39/platts.png" });
    assert.deepEqual(errors, []);
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
