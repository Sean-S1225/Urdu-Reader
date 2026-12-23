// Keep English articles separate from gloss search and Romanized readings.
const tables = new Map(),
  byTarget = new Map(),
  glossIndex = new Map();
const examplesByWord = new Map(),
  matchedCredits = new WeakMap(),
  formTargets = new Map(),
  alternativeKeys = new Map();
function frequencyLabel(w, detail = false) {
  const info = settings.frequency && db.frequency[norm(w)];
  if (!info) return "";
  const [rank, count, articles] = info.map((n) => n.toLocaleString("en-US"));
  if (!detail)
    return '<small class="frequency">Wikipedia #' + rank + "</small>";
  return (
    '<details class="frequency"><summary>Wikipedia #' +
    rank +
    "</summary>" +
    count +
    " occurrences in " +
    articles +
    " articles · all senses</details>"
  );
}
function frequencyOrder(a, b) {
  if (!settings.frequency) return 0;
  return (
    (db.frequency[norm(a)]?.[0] || Infinity) -
      (db.frequency[norm(b)]?.[0] || Infinity) || 0
  );
}
function usage(w) {
  return examplesByWord.get(norm(w)) || 0;
}
function glossKey(l, w, pos, en) {
  return JSON.stringify([l, norm(w), pos, norm(en)]);
}
function matchingSources(t) {
  const [en, pos, , l, w] = t;
  const pack = l === "ur" ? "Reader" : "Hindi";
  if (!settings[pack]) return [];
  if (matchedCredits.has(t)) return matchedCredits.get(t);
  const credits = new Set();
  const word = norm(w),
    target = norm(en);
  for (const e of keys.get(word) || []) {
    if (e.n !== word || e.k !== pack || e.p !== pos) continue;
    for (const s of e.s) {
      const parts = norm(s.g)
        .replace(/[.!?]$/, "")
        .split(/[,;]\s*/);
      if (
        parts.some(
          (part) => norm(part.replace(/^(a|an|the|to) /, "")) === target,
        )
      )
        credits.add(url(s.u, "Wiktionary · " + L[s.t]));
    }
  }
  const result = [...credits];
  matchedCredits.set(t, result);
  return result;
}
function uncommon(text) {
  return Number(
    /\b(rare|archaic|dated|obsolete|historical|dialectal|literary|uncommon|regional)\b/i.test(
      text,
    ),
  );
}
function rankWords(a, b) {
  return (
    uncommon(a[7]) - uncommon(b[7]) ||
    Number(!!matchingSources(b).length) - Number(!!matchingSources(a).length) ||
    frequencyOrder(a[4], b[4]) ||
    usage(b[4]) - usage(a[4])
  );
}
function englishIndex() {
  for (const [form, word, analysis] of db.tableForms)
    add(formTargets, norm(form), { word, analysis });
  const seen = new Set();
  for (const {
    x: [sentence],
  } of samples) {
    if (seen.has(sentence)) continue;
    seen.add(sentence);
    for (const word of new Set(norm(sentence).match(/[\p{L}\p{M}]+/gu) || []))
      examplesByWord.set(word, usage(word) + 1);
  }
  for (const t of db.tables) {
    addTableReading(t);
    add(tables, norm(t[0]), t);
    add(byTarget, norm(t[4]), t);
  }
  for (const e of entries) {
    if (e.k === "Hindi" && e.n.includes("़"))
      add(alternativeKeys, e.n.replaceAll("़", ""), e.w);
    if (e.k === "Reader" && e.n.includes(" "))
      add(alternativeKeys, e.n.replaceAll(" ", ""), e.w);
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
function tableRows(map, key, allow = settings.tables) {
  return allow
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
    frequencyLabel(w) +
    "</span></button>" +
    (matchingSources(t).length
      ? '<div class="meta">Same gloss · ' +
        matchingSources(t).join(" · ") +
        "</div>"
      : "")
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
          const words = group.filter((t) => t[3] === l).sort(rankWords);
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
function sourceMatches(allow = settings.tables) {
  const matches = tableRows(byTarget, norm(lookup), allow);
  const forms =
    allow && settings.Reader && !matches.length
      ? [...(formTargets.get(norm(lookup)) || [])].filter(
          ({ word }) => tableRows(byTarget, norm(word), allow).length,
        )
      : [];
  if (forms.length)
    return (
      '<section class="card">' +
      forms
        .map(
          ({ word, analysis }) =>
            '<button data-word="' +
            esc(word) +
            '">' +
            tag(word, "ur") +
            " · " +
            esc(analysis) +
            " →</button>",
        )
        .join("") +
      "</section>"
    );
  if (!matches.length) return "";
  return (
    '<section class="card">' +
    (!find(lookup).length
      ? '<div class="kicker">' +
        L[matches[0][3]] +
        ' · translation match</div><div class="head">' +
        tag(lookup, matches[0][3]) +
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
function reverseHits(n, all = false) {
  const token = n.match(/[a-z]+/g)?.sort((a, b) => b.length - a.length)[0];
  if (!token) return [];
  const scored = [];
  for (const { e, s, gloss } of glossIndex.get(token) || []) {
    if (
      (all ? lang.value && lang.value !== e.l : !eligible(e)) ||
      !gloss.includes(n) ||
      !spans(gloss, n, norm).length
    )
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
    (a, b) =>
      a.score - b.score ||
      uncommon(a.s.q.join(" ")) - uncommon(b.s.q.join(" ")) ||
      Number(a.e.l !== a.s.t) - Number(b.e.l !== b.s.t) ||
      Number(a.e.k === "Editorial") - Number(b.e.k === "Editorial") ||
      frequencyOrder(a.e.w, b.e.w) ||
      usage(b.e.w) - usage(a.e.w) ||
      a.s.g.length - b.s.g.length,
  );
}
function captionLinks(n) {
  if (!settings.tables || !lang.value) return "";
  const refs = [...(tables.get(n) || [])];
  if (!refs.length || refs.some((t) => t[3] === lang.value)) return "";
  const links = new Set();
  for (const [, pos, caption] of refs) {
    for (const word of norm(caption).match(/[a-z]{5,}/g) || []) {
      if (word === n || links.size >= 4) continue;
      if (
        tableRows(tables, word).some((t) => t[1] === pos) ||
        [...(glossIndex.get(word) || [])].some(
          ({ e, gloss }) =>
            eligible(e) &&
            ["Reader", "Hindi"].includes(e.k) &&
            e.p === pos &&
            gloss.split(/[,;]\s*/).includes(word),
        )
      )
        links.add(word);
    }
  }
  if (!links.size) return "";
  return (
    '<section class="card"><h3>Explore the English wording</h3><p class="note">No direct table translation for ' +
    L[lang.value] +
    ". These words occur in the English sense captions. Each opens a separate search.</p>" +
    [...links]
      .map(
        (w) =>
          '<button class="row" data-english="' +
          esc(w) +
          '">' +
          esc(w) +
          " →</button>",
      )
      .join("") +
    tableCredit(refs[0][0]) +
    "</section>"
  );
}
function renderEnglish(tablesForWord, hits, extra = false) {
  const direct = groupTables(
    tablesForWord
      .slice()
      .sort((a, b) => Number(a[1] === "name") - Number(b[1] === "name")),
  );
  // Collapse only complete, unqualified repetitions of the same gloss.
  // A matching component in a longer definition remains visible in full.
  const represented = new Set(
    tablesForWord.flatMap((t) =>
      matchingSources(t).length ? [glossKey(t[3], t[4], t[1], t[0])] : [],
    ),
  );
  const repeated = new Set(
    hits.filter(
      ({ e, s, score }) =>
        score === 0 &&
        ["Reader", "Hindi"].includes(e.k) &&
        e.l === s.t &&
        !s.q.length &&
        represented.has(glossKey(e.l, e.w, e.p, query)),
    ),
  );
  const sections = [
    [
      "Matching definitions",
      hits.filter((x) => x.score < 3 && !repeated.has(x)),
    ],
    ["Also credited in translation tables", [...repeated]],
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
    const related = label !== "Matching definitions" && content.length > 0;
    content +=
      (related
        ? '<details class="card"><summary>'
        : '<section class="card"><h3>') +
      label +
      " · " +
      list.length +
      (related ? "</summary>" : "</h3>") +
      '<p class="note">English text found in Reader glosses. Check the full meaning.</p>' +
      list
        .slice(0, limit)
        .map(
          ({ e, s }) =>
            '<div class="reverse"><button data-word="' +
            esc(e.w) +
            '">' +
            tag(e.w, e.l) +
            frequencyLabel(e.w) +
            "</button><div>" +
            esc(s.g) +
            (s.q.length
              ? " <small>(" + esc(s.q.join(", ")) + ")</small>"
              : "") +
            credit(e, s) +
            "</div></div>",
        )
        .join("") +
      (related ? "</details>" : "</section>");
  }
  if (!content && !extra) {
    const near = new Set();
    const key = norm(query);
    if (settings.tables && /^[a-z]{4,24}$/.test(key))
      editKeys(key, (k) => {
        if (tableRows(tables, k).length) near.add(k);
      });
    content =
      '<section class="card"><h3>No English matches in the enabled sources.</h3>' +
      (near.size
        ? "<p>Did you mean…</p>" +
          [...near]
            .sort(
              (a, b) =>
                tableRows(tables, b).length - tableRows(tables, a).length,
            )
            .slice(0, 5)
            .map(
              (k) =>
                '<button class="row" data-english="' +
                esc(k) +
                '">' +
                esc(k) +
                " →</button>",
            )
            .join("")
        : "<p>Try a shorter word or choose another search direction.</p>") +
      "<button data-settings>Choose sources →</button></section>";
  }
  return (
    '<div class="stack"><div>' +
    title +
    baseLinks() +
    "</div>" +
    content +
    captionLinks(norm(query)) +
    more(Math.max(direct.length, ...sections.map((s) => s[1].length))) +
    '<button data-sentence="' +
    esc(query) +
    '">Search example translations →</button></div>'
  );
}
function spellingSuggestions(n) {
  const alternatives = [...(alternativeKeys.get(n) || [])].filter(
    (w) => find(w).length,
  );
  if (!alternatives.length) return "";
  return (
    '<section class="card"><h3>Similar spellings</h3><p class="note">These entries differ in dots or spacing. Check the meaning before using them.</p>' +
    alternatives
      .map(
        (w) =>
          '<button class="equiv" data-word="' +
          esc(w) +
          '">' +
          tag(w, /़/.test(w) ? "hi" : "ur") +
          "</button>",
      )
      .join("") +
    "</section>"
  );
}
let prefixes;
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
  if (!prefixes) prefixes = [...tables.keys()].sort();
  let lo = 0,
    hi = prefixes.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (prefixes[mid] < n) lo = mid + 1;
    else hi = mid;
  }
  const candidates = [];
  for (let i = lo; i < prefixes.length && prefixes[i].startsWith(n); i++) {
    const k = prefixes[i];
    if (k !== n && tableRows(tables, k).length) candidates.push(k);
  }
  candidates.sort(
    (a, b) => a.length - b.length || tables.get(b).size - tables.get(a).size,
  );
  for (const k of candidates.slice(0, 5 - matches.length)) addRow(k);
  return matches.join("");
}

// Always preserve the surface search and the reader's choice of destination.
const exceptions = /*WORDNET*/ null;
function baseWords(n) {
  if (!/^[a-z]{3,40}$/.test(n)) return [];
  const choices = new Set(
    Object.hasOwn(exceptions.forms, n) ? exceptions.forms[n] : [],
  );
  for (const [ending, additions] of [
    ["ies", ["y"]],
    ["es", [""]],
    ["s", [""]],
    ["ied", ["y"]],
    ["ed", ["", "e"]],
    ["ing", ["", "e"]],
  ]) {
    if (!n.endsWith(ending)) continue;
    const stem = n.slice(0, -ending.length);
    for (const end of additions) choices.add(stem + end);
    if (["ed", "ing"].includes(ending) && /(.)\1$/u.test(stem))
      choices.add(stem.slice(0, -1));
  }
  return [...choices].filter(
    (w) =>
      w.length > 1 &&
      (tableRows(tables, w).length || reverseHits(w).some((h) => h.score < 3)),
  );
}
function baseLinks() {
  const words = baseWords(norm(query));
  if (!words.length) return "";
  return (
    '<div class="baseWords">Possible base ' +
    (words.length === 1 ? "word" : "words") +
    " " +
    words
      .map(
        (w) =>
          '<button data-english="' + esc(w) + '">' + esc(w) + " →</button>",
      )
      .join("") +
    "</div>"
  );
}
