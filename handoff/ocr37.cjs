// Run from the primary checkout. No web access, training or source corrections.
const {
  createWorker,
  PSM,
} = require("../artifacts/ocr16/node_modules/tesseract.js");
const fs = require("node:fs");
const crypto = require("node:crypto");
const dir = "reports/m37";
const hash = (path) =>
  crypto.createHash("sha256").update(fs.readFileSync(path)).digest("hex");
(async () => {
  const results = {};
  for (const name of ["ara", "urd", "fas", "Arabic"]) {
    const model = dir + "/models/" + name + ".traineddata";
    const worker = await createWorker(name, 1, {
      langPath: dir + "/models",
      gzip: false,
      cacheMethod: "none",
    });
    try {
      await worker.setParameters({ tessedit_pageseg_mode: PSM.SINGLE_LINE });
      const items = [];
      for (const style of ["plain", "thin"])
        for (let id = 1; id <= 37; id++) {
          const path = "reports/p19/" + id + "-ur-" + style + ".png";
          const { data } = await worker.recognize(path);
          items.push({ id, style, sha: hash(path), text: data.text });
        }
      results[name] = { model: hash(model), items };
      console.log(name, items.length);
    } finally {
      await worker.terminate();
    }
  }
  fs.writeFileSync(dir + "/ocr.json", JSON.stringify(results, null, 2));
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
