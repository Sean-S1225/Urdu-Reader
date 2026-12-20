const fs = require("node:fs");
const {
  createWorker,
  PSM,
} = require("./artifacts/ocr16/node_modules/tesseract.js");
const dir = "reports/m17";
(async () => {
  for (const [name, lang, psm] of [
    ["body", "eng", PSM.SINGLE_BLOCK],
    ["head", "urd", PSM.SINGLE_LINE],
    ["thin", "urd", PSM.RAW_LINE],
    ["aligned", "urd", PSM.SINGLE_LINE],
  ]) {
    const worker = await createWorker(lang, 1, {
      langPath: "reports/m16",
      cacheMethod: "none",
    });
    const rows = {},
      start = Date.now();
    try {
      await worker.setParameters({ tessedit_pageseg_mode: psm });
      for (const id of [
        ...JSON.parse(fs.readFileSync(dir + "/order.json")),
        ...Object.keys(JSON.parse(fs.readFileSync(dir + "/fresh.json"))),
      ]) {
        const file = dir + "/" + name + "/" + id + ".png";
        if (!fs.existsSync(file)) continue;
        const { data } = await worker.recognize(file);
        rows[id] = data.text.trim();
        if (Object.keys(rows).length % 40 === 0)
          fs.writeFileSync(dir + "/" + name + ".json", JSON.stringify(rows));
      }
      fs.writeFileSync(dir + "/" + name + ".json", JSON.stringify(rows));
      console.log(name, Object.keys(rows).length, Date.now() - start);
    } finally {
      await worker.terminate();
    }
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
