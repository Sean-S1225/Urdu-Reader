// The sentence search and all paradigm cells share the same active records.
// Single tokens and adjacent pairs cover every displayed table cell.
let corpusCache;
function activeCorpus() {
  const key = JSON.stringify([
    lang.value,
    settings.examples,
    settings.parallel,
    settings.wiki,
    settings.Reader,
    settings.Hindi,
  ]);
  if (corpusCache?.key === key) return corpusCache;
  const records = [],
    index = new Map();
  function register(record) {
    records.push(record);
    const text = record.x[0];
    const tokens = [...text.matchAll(/[\p{L}\p{M}\p{N}\u200c\u200d]+/gu)];
    for (let i = 0; i < tokens.length; i++) {
      const here = tokens[i];
      add(index, norm(here[0]), record);
      if (
        i > 0 &&
        /^\s+$/u.test(
          text.slice(tokens[i - 1].index + tokens[i - 1][0].length, here.index),
        )
      )
        add(
          index,
          norm(text.slice(tokens[i - 1].index, here.index + here[0].length)),
          record,
        );
    }
  }
  if (settings.examples)
    for (const sample of samples) if (eligible(sample.e)) register(sample);
  if (settings.parallel)
    for (const p of db.parallel)
      if (!lang.value || lang.value === p[0])
        register({ p, x: [p[2], p[5], "", [], []] });
  if (settings.wiki)
    for (const wiki of db.wiki)
      if (!lang.value || lang.value === wiki[0])
        register({ wiki, x: [wiki[2], "", "", [], []] });
  return (corpusCache = { key, records, index });
}
function wikiCredit([l, id, , title]) {
  return (
    url(
      "https://" + l + ".wikipedia.org/?curid=" + encodeURIComponent(id),
      "Wikipedia · " + title,
    ) +
    " · November 2023 · " +
    url("https://creativecommons.org/licenses/by-sa/3.0/", "CC BY-SA 3.0")
  );
}
function readingLinks() {
  const strip = $("reading");
  strip.replaceChildren();
  if (mode !== "word") return;
  const jumps = [
    [".paradigm", "Inflections"],
    [".previews", "Also found in"],
    [".evidence", "Additional sources"],
  ];
  for (const [selector, label] of jumps) {
    const section = out.querySelector(selector);
    if (!section) continue;
    const button = document.createElement("button");
    button.textContent =
      label +
      (selector === ".previews"
        ? " · " + section.querySelectorAll("[data-peek]").length
        : "") +
      " ↓";
    button.onclick = () => {
      if (selector === ".paradigm") section.open = true;
      section.tabIndex = -1;
      section.focus({ preventScroll: true });
      section.scrollIntoView({ block: "start" });
    };
    strip.append(button);
  }
  if (strip.childElementCount) {
    const b = document.createElement("button");
    b.dataset.sentence = query;
    b.textContent = "Examples →";
    strip.append(b);
  }
}

// Return to the exact table and cell even for homographs with several paradigms.
let originCell = null;
function followExamples(button) {
  const table = button.closest(".paradigm");
  originCell = table
    ? {
        query,
        examples: button.dataset.sentence,
        language: lang.value,
        table: [...out.querySelectorAll(".paradigm")].indexOf(table),
        button: [...table.querySelectorAll("[data-sentence]")].indexOf(button),
      }
    : null;
  go("sent", button.dataset.sentence);
}
function restoreCell() {
  if (!originCell) return;
  const point = originCell;
  if (
    mode === "sent" &&
    query === point.examples &&
    lang.value === point.language
  ) {
    const back = document.createElement("button");
    back.textContent = "← Back to inflections · " + point.query;
    back.onclick = () => go("word", point.query);
    $("reading").append(back);
    return;
  }
  originCell = null;
  if (mode !== "word" || query !== point.query || lang.value !== point.language)
    return;
  const grid = out.querySelectorAll(".paradigm")[point.table];
  if (!grid) return;
  grid.open = true;
  const link = grid.querySelectorAll("[data-sentence]")[point.button];
  if (link?.dataset.sentence === point.examples)
    link.focus({ preventScroll: true });
  grid.scrollIntoView({ block: "center" });
}
