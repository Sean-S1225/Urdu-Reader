const fs = require("node:fs");
const {
  createWorker,
  PSM,
} = require("../artifacts/ocr16/node_modules/tesseract.js");
const out = "reports/p19/",
  split = process.argv[2];
const boxes = JSON.parse(fs.readFileSync(out + split + "-boxes.json"));
(async () => {
  const log = {};
  for (const [lang, fields] of Object.entries({
    urd: ["ur"],
    hin: ["hi"],
    eng: ["body", "rest", "mark"],
  })) {
    if (!Object.values(boxes).some((row) => fields.some((f) => row.boxes[f])))
      continue;
    const worker = await createWorker(lang, 1, {
      langPath: lang === "hin" ? out.slice(0, -1) : "reports/m16",
      cacheMethod: "none",
    });
    try {
      for (const kind of split === "old" ? ["plain"] : ["plain", "thin"]) {
        const start = performance.now();
        for (const field of fields) {
          const psm =
            field === "rest"
              ? PSM.SINGLE_BLOCK
              : field === "mark"
                ? PSM.SINGLE_CHAR
                : PSM.SINGLE_LINE;
          await worker.setParameters({ tessedit_pageseg_mode: psm });
          for (const [key, row] of Object.entries(boxes)) {
            if (!row.boxes[field]) continue;
            const id = [key, field, kind].join("-");
            const { data } = await worker.recognize(out + id + ".png");
            log[id] = [data.text, data.confidence];
          }
        }
        console.log(split, lang, kind, performance.now() - start);
      }
    } finally {
      await worker.terminate();
    }
  }
  const file = out + split + "-tess.json",
    data = JSON.stringify(log, null, 2);
  if (fs.existsSync(file) && fs.readFileSync(file, "utf8") !== data)
    throw Error("Changed OCR");
  fs.writeFileSync(file, data);
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
