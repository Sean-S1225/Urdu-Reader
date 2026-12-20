const { chromium } = require("../../yomitan/node_modules/playwright");
const fs = require("node:fs");
const dir = "reports/p19/";
const lines = [
  "یہ ایک کتاب ہے",
  "آج موسم اچھا ہے",
  "پاکستان",
  "اردو زبان",
  "پانی",
];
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
    const page = await browser.newPage({ offline: true });
    await page.setContent(
      '<style>@font-face {font-family:control;src:local("Noto Nastaliq Urdu")}span{display:inline-block;padding:12px 24px;font:52px/2.6 control,serif}</style><span lang="ur" dir="rtl"></span>',
    );
    for (const [i, line] of lines.entries()) {
      const span = page.locator("span");
      await span.evaluate((node, text) => (node.textContent = text), line);
      await page.evaluate(() => document.fonts.ready);
      await span.screenshot({ path: dir + "control" + i + ".png" });
    }
    console.log(
      await page.evaluate(() => Array.from(document.fonts, (f) => f.status)),
    );
    fs.writeFileSync(dir + "control.json", JSON.stringify(lines));
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
