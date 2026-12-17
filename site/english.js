// Keep English articles separate from gloss search and Romanized readings.
const tables = new Map(),
  byTarget = new Map(),
  glossIndex = new Map();
let direction = "auto";
function englishIndex() {
  for (const t of db.tables) {
    add(tables, norm(t[0]), t);
    add(byTarget, norm(t[4]), t);
  }
  for (const e of entries)
    for (const s of e.s) {
      const gloss = norm(s.g),
        item = { e, s, gloss };
      for (const token of new Set(gloss.match(/[a-z]+/g) || []))
        add(glossIndex, token, item);
    }
}
function tableCredit(en) {
  return url(
    "https://en.wiktionary.org/wiki/" + encodeURIComponent(en) + "#English",
    "Wiktionary · English table",
  );
}
function tableRows(map, key) {
  return settings.tables
    ? [...(map.get(key) || [])].filter(
        (t) => !lang.value || lang.value === t[3],
      )
    : [];
}
function fromEnglish(t) {
  const [, , , l, w, raw, roman, tags] = t;
  return (
    '<button class="equiv" data-word="' +
    esc(w) +
    '">' +
    tag(raw, l) +
    "<span>" +
    (roman ? "<i>" + esc(roman) + "</i>" : "") +
    (tags ? "<small>" + esc(tags) + "</small>" : "") +
    "</span></button>"
  );
}
function groupTables(items) {
  const bySense = new Map();
  for (const t of items) add(bySense, JSON.stringify(t.slice(0, 3)), t);
  return Array.from(bySense.values()).map((set) => {
    const group = [...set],
      [en, pos, sense] = group[0];
    return (
      '<section class="card table"><div class="meta"><span class="pos">' +
      esc(pos) +
      "</span>" +
      tableCredit(en) +
      "</div><h3>" +
      esc(sense || en + " · no sense caption supplied") +
      '</h3><div class="languages">' +
      Object.keys(L)
        .map((l) => {
          const words = group.filter((t) => t[3] === l);
          if (!words.length) return "";
          return (
            '<div><div class="kicker">' +
            L[l] +
            "</div>" +
            words.map(fromEnglish).join("") +
            "</div>"
          );
        })
        .join("") +
      "</div></section>"
    );
  });
}
function sourceMatches() {
  const matches = tableRows(byTarget, norm(query));
  if (!matches.length) return "";
  return (
    '<section class="card">' +
    (!find(query).length
      ? '<div class="kicker">' +
        L[matches[0][3]] +
        ' · translation match</div><div class="head">' +
        tag(query, matches[0][3]) +
        "</div>"
      : "") +
    '<h3>Listed in English translation tables</h3><p class="note">Each English entry lists this spelling for the sense shown.</p>' +
    matches
      .slice(0, limit)
      .map(
        ([en, pos, caption, l, w, raw, r, tags]) =>
          '<div class="backlink"><button data-word="' +
          esc(en) +
          '">' +
          esc(en) +
          " · " +
          esc(pos) +
          " →</button>" +
          esc(caption || "No sense caption supplied") +
          '<div class="meta">' +
          tag(raw, l) +
          " " +
          esc([r, tags].filter(Boolean).join(" · ")) +
          " " +
          tableCredit(en) +
          "</div></div>",
      )
      .join("") +
    more(matches.length) +
    "</section>"
  );
}
function reverseHits(n) {
  const token = n.match(/[a-z]+/g)?.sort((a, b) => b.length - a.length)[0];
  if (!token) return [];
  const scored = [];
  for (const { e, s, gloss } of glossIndex.get(token) || []) {
    if (!eligible(e) || !gloss.includes(n) || !spans(gloss, n, norm).length)
      continue;
    // Match gloss components, keeping the complete text visible for context.
    const whole = gloss.replace(/[.!?]$/, "");
    const parts = whole.split(/[,;]\s*/);
    let score =
      whole === n
        ? 0
        : parts.includes(n)
          ? 1
          : parts.some(
                (x) =>
                  x
                    .replace(/^(a|an|the|to) /, "")
                    .replace(/ \([^()]*\)$/, "") === n,
              )
            ? 2
            : whole.split(/\s+/).length <= 5
              ? 3
              : 4;
    scored.push({ e, s, score });
  }
  return scored.sort(
    (a, b) => a.score - b.score || a.s.g.length - b.s.g.length,
  );
}
function renderEnglish(tablesForWord, hits) {
  const direct = groupTables(tablesForWord);
  const sections = [
    ["Matching definitions", hits.filter((x) => x.score < 3)],
    ["Related definitions", hits.filter((x) => x.score >= 3)],
  ];
  const title =
    '<div class="kicker">English lookup</div><h2>' +
    esc(query) +
    '</h2><div class="meta">' +
    tablesForWord.length +
    " table translations · " +
    hits.length +
    " definition matches</div>";
  let content = direct.length
    ? '<div class="stack">' + direct.slice(0, limit).join("") + "</div>"
    : "";
  for (const [label, list] of sections) {
    if (!list.length) continue;
    content +=
      '<section class="card"><h3>' +
      label +
      " · " +
      list.length +
      '</h3><p class="note">English text found in Reader glosses. Check the full meaning.</p>' +
      list
        .slice(0, limit)
        .map(
          ({ e, s }) =>
            '<div class="reverse"><button data-word="' +
            esc(e.w) +
            '">' +
            tag(e.w, e.l) +
            "</button><div>" +
            esc(s.g) +
            (s.q.length
              ? " <small>(" + esc(s.q.join(", ")) + ")</small>"
              : "") +
            credit(e, s) +
            "</div></div>",
        )
        .join("") +
      "</section>";
  }
  if (!content)
    content =
      '<section class="card">No English matches in the enabled sources.</section>';
  return (
    '<div class="stack"><div>' +
    title +
    "</div>" +
    content +
    more(Math.max(direct.length, ...sections.map((s) => s[1].length))) +
    '<button data-sentence="' +
    esc(query) +
    '">Search example translations →</button></div>'
  );
}
function dictionary() {
  const n = norm(query),
    native = nativeScript.test(n);
  const targets = native ? sourceMatches() : "";
  const words = find(query);
  if (native)
    return (words.length || !targets ? readerResults() : "") + targets;
  const rows = tableRows(tables, n),
    hits = reverseHits(n);
  const hasEnglish = rows.length || hits.length;
  if (!hasEnglish && direction === "auto") return readerResults();
  const selected =
    direction === "auto"
      ? rows.length || !words.length
        ? "english"
        : "roman"
      : direction;
  const switches =
    '<div class="directions" aria-label="Search interpretation">' +
    [
      ["english", "English"],
      ["roman", "Romanized"],
    ]
      .filter(([id]) => id !== "roman" || words.length || selected === "roman")
      .map(
        ([id, label]) =>
          '<button data-direction="' +
          id +
          '" aria-pressed="' +
          (selected === id) +
          '">' +
          label +
          "</button>",
      )
      .join("") +
    "</div>";
  return (
    switches +
    (selected === "english" ? renderEnglish(rows, hits) : readerResults())
  );
}
function englishSuggestions(text) {
  if (!settings.tables || nativeScript.test(text)) return "";
  const n = norm(text),
    matches = [];
  const addRow = (key) => {
    const t = tableRows(tables, key)[0];
    if (t)
      matches.push(
        '<button class="result" data-english="' +
          esc(t[0]) +
          '">' +
          esc(t[0]) +
          " <small>English · " +
          esc(t[2] || t[1]) +
          "</small></button>",
      );
  };
  addRow(n);
  for (const k of tables.keys()) {
    if (matches.length === 3) break;
    if (k !== n && k.startsWith(n)) addRow(k);
  }
  return matches.join("");
}
