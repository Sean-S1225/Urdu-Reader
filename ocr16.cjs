// No network requests. Both language packs come from the local npm install.
const fs = require("node:fs");
const {
  createWorker,
  PSM,
} = require("./artifacts/ocr16/node_modules/tesseract.js");
(async () => {
  const dir = "reports/m16";
  fs.mkdirSync(dir, { recursive: true });
  for (const lang of ["urd", "eng"])
    fs.copyFileSync(
      "artifacts/ocr16/node_modules/@tesseract.js-data/" +
        lang +
        "/4.0.0_best_int/" +
        lang +
        ".traineddata.gz",
      dir + "/" + lang + ".traineddata.gz",
    );
  for (const languages of ["urd+eng", "eng+urd"]) {
    const worker = await createWorker(languages, 1, {
      langPath: dir,
      cacheMethod: "none",
    });
    try {
      await worker.setParameters({ tessedit_pageseg_mode: PSM.SINGLE_BLOCK });
      const records = {};
      for (const line of fs
        .readFileSync("raw/platts15.tsv", "utf8")
        .trim()
        .split("\n")) {
        const id = line.split("\t")[0];
        const { data } = await worker.recognize(
          "reports/m13/entry-" + id + ".png",
        );
        records[id] = data.text;
      }
      fs.writeFileSync(
        dir + "/" + languages + ".json",
        JSON.stringify(records),
      );
    } finally {
      await worker.terminate();
    }
  }
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
