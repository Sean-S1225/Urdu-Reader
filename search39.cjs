const { chromium } = require("../yomitan/node_modules/playwright");
const { pathToFileURL } = require("node:url");
const fs = require("node:fs");
const out = "reports/m39";
fs.mkdirSync(out, { recursive: true });
const baseline = process.argv.includes("--baseline");
(async () => {
  const browser = await chromium.launch({ channel: "chromium" });
  try {
    const p = await browser.newPage();
    await p.goto(
      pathToFileURL(
        "artifacts/Lafz-web-" + (baseline ? "M38" : "preview") + ".html",
      ).href,
    );
    await p.waitForSelector("#q:enabled", { timeout: 60000 });
    const manual = fs
      .readFileSync("docs/search39.tsv", "utf8")
      .trim()
      .split("\n")
      .slice(1)
      .map((row) => row.split("\t"));
    const result = await p.evaluate((manual) => {
      const rows = [],
        inventory = {};
      for (const lang of ["ur", "hi"]) {
        setDirection(lang + "-en");
        for (const [input, ur, hi] of manual) {
          const expected = lang === "ur" ? ur : hi;
          const a = romanCandidates(input, false, true);
          rows.push({
            lang,
            type: "everyday",
            input,
            expected,
            top: a[0]?.surface || "",
            rank: a.findIndex((i) => norm(i.surface) === norm(expected)) + 1,
            any: a.length > 0,
            correction: a[0]?.rank >= 3,
          });
        }
        inventory[lang] = [
          ...new Set(
            [...keys.keys()]
              .filter((w) => find(w).length)
              .concat(
                [...byTarget.keys()].filter(
                  (w) => tableRows(byTarget, w).length,
                ),
              ),
          ),
        ];
        const seen = new Set();
        const pool = entries
          .filter(
            (e) =>
              e.l === lang &&
              ["Reader", "Hindi"].includes(e.k) &&
              /^[a-z]{4,14}$/.test(e.roman) &&
              db.frequency[e.n] &&
              !/^(phul|pul|khayal|azadi|fehrist|fihrist|mohabbat|muhabbat|kitab|larka|larki|ladka|ladki|kutta|acha|accha|achha|pani|zindagi|main)$/.test(
                e.roman,
              ),
          )
          .sort((a, b) => frequencyOrder(a.w, b.w));
        for (const e of pool) {
          if (seen.size === 500) break;
          if (seen.has(e.n)) continue;
          seen.add(e.n);
          const r = e.r
            .normalize("NFD")
            .replaceAll("ā".normalize("NFD"), "aa")
            .replaceAll("ū".normalize("NFD"), "oo")
            .replaceAll("ī".normalize("NFD"), "ee")
            .replaceAll("ś".normalize("NFD"), "sh")
            .replaceAll("ṣ".normalize("NFD"), "sh")
            .replaceAll("ṛ".normalize("NFD"), "d")
            .replace(/\p{M}/gu, "")
            .toLowerCase();
          const variants = {
            plain: r,
            unaspirated: r.replace(/([bgktdp])h/, "$1"),
            vowelDrop: r.replace(
              /([bcdfghjklmnpqrstvwxyz])[aiu](?=[bcdfghjklmnpqrstvwxyz])/,
              "$1",
            ),
            typo: r.slice(0, 2) + "z" + r.slice(2),
          };
          const tried = new Set();
          for (const [type, input] of Object.entries(variants)) {
            if (tried.has(input)) continue;
            tried.add(input);
            const a = romanCandidates(input, false, true);
            rows.push({
              lang,
              type,
              input,
              expected: e.w,
              top: a[0]?.surface || "",
              rank: a.findIndex((i) => norm(i.surface) === e.n) + 1,
              any: a.length > 0,
            });
          }
        }
      }
      return { rows, inventory };
    }, manual);
    fs.writeFileSync(out + "/keys.json", JSON.stringify(result.inventory));
    fs.writeFileSync(
      out + (baseline ? "/before" : "/after") + ".json",
      JSON.stringify(result.rows),
    );
    for (const type of new Set(result.rows.map((r) => r.type))) {
      const a = result.rows.filter((r) => r.type === type);
      console.log(
        type,
        a.length,
        a.filter((r) => r.rank === 1).length,
        a.filter((r) => r.rank > 0 && r.rank <= 5).length,
        a.filter((r) => !r.any).length,
      );
    }
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
