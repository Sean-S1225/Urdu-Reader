const { chromium } = require("../yomitan/node_modules/playwright");
const { serve } = require("./serve16.cjs");
const { pathToFileURL } = require("node:url");
const fs = require("node:fs");
const median = (xs) =>
  xs.slice().sort((a, b) => a - b)[Math.floor(xs.length / 2)];
(async () => {
  const b = await chromium.launch({ channel: "chromium", headless: true });
  const site = await serve("web", 0);
  try {
    const log = [];
    const beta = process.argv.includes("--beta");
    const targets = beta
      ? ["Lafz-web-M38.html", "Lafz-web-preview.html", "web"]
      : ["Lafz-M34.html", "Lafz.html", "web"];
    for (let round = 0; round < 3; round++)
      for (const target of targets) {
        if (target !== "web" && !fs.existsSync("artifacts/" + target)) continue;
        const p = await b.newPage({
          viewport: { width: 390, height: 844 },
          isMobile: true,
          hasTouch: true,
        });
        const cdp = await p.context().newCDPSession(p);
        await p.goto(
          target === "web"
            ? site.origin
            : pathToFileURL("artifacts/" + target).href,
        );
        await p.waitForSelector("#q:enabled", { timeout: 60000 });
        const ready = await p.evaluate(() => performance.now());
        const heap = await cdp.send("Runtime.getHeapUsage");
        const times = await p.evaluate(async () => {
          const times = [];
          for (const text of [
            "خیال",
            "آم",
            "کتاب",
            "पढ़ना",
            "आम",
            "फ़ेहरिस्त",
            "پھول",
            "محبت",
            "किताब",
            "पानी",
          ]) {
            const start = performance.now();
            go("word", text);
            while (document.title !== text + " · Lafz") {
              if (performance.now() - start > 5000)
                throw Error("Route timed out");
              await new Promise(requestAnimationFrame);
            }
            await new Promise(requestAnimationFrame);
            times.push(performance.now() - start);
          }
          return times;
        });
        log.push({
          target,
          round,
          ready,
          heapMiB: Math.round(heap.usedSize / 1048576),
          lookup: median(times),
          times,
        });
        await p.close();
      }
    for (const target of targets) {
      const rows = log.filter((r) => r.target === target);
      if (rows.length)
        console.log(
          target,
          ...["ready", "heapMiB", "lookup"].map((key) => [
            key,
            median(rows.map((r) => r[key])),
          ]),
        );
    }
    const dir = beta ? "reports/m39" : "reports/m35";
    fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(dir + "/perf.json", JSON.stringify(log, null, 2));
  } finally {
    await b.close();
    site.server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
