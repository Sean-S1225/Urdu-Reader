const { chromium } = require("../yomitan/node_modules/playwright");
const { expect } = require("../yomitan/node_modules/@playwright/test");
const { pathToFileURL } = require("node:url");
const folder = "reports/m22/";
require("node:fs").mkdirSync(folder, { recursive: true });
(async () => {
  const b = await chromium.launch({ channel: "chromium", headless: true });
  try {
    const p = await b.newPage({
      offline: true,
      viewport: { width: 1024, height: 1050 },
    });
    const errors = [];
    p.on("pageerror", (e) => {
      console.error(e);
      errors.push(e.message);
    });
    p.setDefaultTimeout(12000);
    const go = async (name) =>
      p.goto(pathToFileURL("artifacts/Lafz-" + name + ".html").href);
    await go("Script-Lab");
    await expect(p.locator("#count")).toContainText("1,089".replace(",", ""));
    await expect(p.locator("#choices")).toContainText("फ़ेहरिस्त");
    await p.click("#trials button:nth-child(2)");
    await expect(p.locator("#choices")).toContainText("Needs context");
    await expect(p.locator("#choices")).toContainText("عام");
    await expect(p.locator("#choices")).toContainText("آم");
    await p.locator("#results summary").first().click();
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: folder + "lab.png" });
    await p.selectOption("#from", "hi");
    await expect(p.locator("#count")).toContainText("896");
    await p.selectOption("#status", "diff");
    await expect(p.locator("#count")).toContainText("of 8");
    await p.selectOption("#status", "skip");
    await expect(p.locator("#results")).toContainText("Withheld");
    await p.fill("#filter", "<svg/onload>");
    await expect(p.locator("#count")).toContainText("No matches");
    await p.fill("#filter", "");
    await p.click("#next");
    await expect(p.locator("#count")).toContainText("11–20");
    await p.setViewportSize({ width: 375, height: 825 });
    expect(await p.evaluate(() => document.documentElement.scrollWidth)).toBe(
      375,
    );
    console.log("Script lab PASS");
    for (const design of ["Reference", "Modern", "Study"]) {
      await go(design);
      await expect(p.locator("#q")).toBeEnabled({ timeout: 45000 });
      await expect(p.locator("body")).toHaveAttribute(
        "data-design",
        design.toLowerCase(),
      );
      await expect(p.locator("#q")).toHaveValue("خیال");
      if (design === "Study") {
        const toggle = p.locator(".recall").first(),
          meaning = p.locator(".meaning").first();
        await toggle.click();
        await expect(meaning).toBeHidden();
        await toggle.click();
        await expect(meaning).toBeVisible();
      }
    }
    console.log("Launchers and recall PASS");
    for (const l of ["ur", "hi", "en"]) {
      await p.click("#sources");
      await p.selectOption("#locale", l);
      await p.click("#close");
      await expect(p.locator("#word")).toHaveAttribute("lang", l);
      await expect(p.locator(".bar")).toHaveAttribute(
        "dir",
        l === "ur" ? "rtl" : "ltr",
      );
      expect(await p.evaluate(() => document.documentElement.scrollWidth)).toBe(
        375,
      );
    }
    console.log("Navigation preview PASS");
    for (const [w, lemma] of [
      ["went", "go"],
      ["children", "child"],
      ["books", "book"],
    ]) {
      await p.fill("#q", w);
      await p.press("#q", "Enter");
      await expect(p.locator(".baseWords").first()).toContainText(lemma);
      await p
        .locator(".baseWords button")
        .filter({ hasText: lemma })
        .first()
        .click();
      await expect(p.locator("#q")).toHaveValue(lemma);
    }
    console.log("English forms PASS");
    expect(errors).toEqual([]);
  } finally {
    await b.close();
  }
})();
