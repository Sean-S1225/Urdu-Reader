// Direction belongs in the URL. Keep the corpus filter separate from the input script.
const direction = $("language");
const lang = {
  get value() {
    return direction.value.slice(0, 2);
  },
};
const romanInput = () => direction.value.includes("-");
const crossInput = () => /-(hi|ur)$/.test(direction.value);
const scriptOf = (w) =>
  /[ऀ-ॿ]/u.test(w) ? "hi" : /[؀-ۿ]/u.test(w) ? "ur" : "en";
let lookup = "",
  interpretation = "",
  preferredEntry = null;
function setDirection(value) {
  direction.value = value;
  if (direction.selectedIndex < 0) direction.value = "";
  $("swap").disabled = !direction.value;
}
function targetLanguage() {
  return direction.value.split("-")[1] || direction.value;
}
function adaptDirection(w) {
  if (!direction.value || !w) return;
  const l = scriptOf(w);
  if (l === "en") return;
  if (!romanInput() || lang.value !== l)
    setDirection(
      l +
        "-" +
        (crossInput() && l !== targetLanguage() ? targetLanguage() : "en"),
    );
}
function switchDirection() {
  if (!direction.value) return;
  const old = lang.value,
    target = targetLanguage();
  const value = !romanInput()
    ? old + "-en"
    : target === "en"
      ? old
      : target + "-" + old;
  // Don't ask for an English translation of an arbitrary homograph on swap.
  const links =
    crossInput() && q.value.trim() === query
      ? [
          ...new Set(
            find(lookup)
              .filter((e) => e.n === norm(lookup))
              .flatMap((e) => e.c),
          ),
        ]
      : [];
  setDirection(value);
  changeDirection(links.length === 1 ? links[0] : "");
  q.focus();
}
function changeDirection(text) {
  settings.direction = direction.value;
  remember();
  if (!text && mode === "home") {
    q.value = "";
    render();
  } else go(mode === "sent" ? "sent" : "word", text);
}
const romanKeys = new Map(),
  looseKeys = new Map(),
  variants = new Map();
const loose = (w) =>
  w
    .replace(/ein$/g, "en")
    .replace(/chh|cch/g, "ch")
    .replace(/fi(?=hr)/g, "fe")
    .replace(/o(?=h[a-z]{3})/g, "u")
    .replace(/([aeiou])n(?=[ ]|$)/g, "$1")
    .replace(/([aeiou])d(?=h)/g, "$1r")
    .replace(/([kg]h)e(?=y)/g, "$1a")
    .replace(/([pbtdkgcj])h/g, "$1")
    .replace(/q/g, "k")
    .replace(/w/g, "v")
    .replace(/ai|ay/g, "e");
const variant = (w) => w.replace(/^آ/, "ا").replaceAll("़", "");
// Lookup-only variant. Keep the Reader spelling and sense provenance intact.
const nativeAliases = new Map([["मोहब्बत", "मुहब्बत"]]);
// Search hints only. Avoid extending ambiguous substitutions to unrelated words.
const informal = new Map();
const informalWords = new Map();
for (const [words, aliases] of [
  ["چائے चाय", "chai chay chaay"],
  ["کیوں क्यों", "kyon kyun kyoon"],
  ["کیسا कैसा", "kaisa"],
  ["بہت बहुत", "bohat bohot"],
  ["شہر शहर", "sheher shehar"],
  ["بچہ बच्चा", "bacha bachcha"],
  ["بہن बहन", "behen behn"],
  ["زبان ज़बान", "zuban zabaan"],
])
  for (const word of words.split(" "))
    informalWords.set(norm(word), aliases.split(" "));
function addSpelling(e) {
  if (!["Reader", "Hindi"].includes(e.k)) return;
  if (variant(e.n) !== e.n) add(variants, variant(e.n), e);
  for (const alias of informalWords.get(e.n) || []) {
    const key = latin(alias);
    add(informal, key, { key, e, surface: e.w });
  }
  if (!e.roman) return;
  const register = (key, surface = e.w) => {
    if (!key) return;
    const item = { key, e, surface };
    add(romanKeys, key, item);
    add(looseKeys, loose(key), item);
    // Only a documented retroflex flap licenses a d-like search alias.
    if (e.r.includes("ṛ")) {
      const flap = latin(e.r).indexOf("r", latin(e.r.split("ṛ")[0]).length);
      if (flap >= 0 && key[flap] === "r")
        add(
          looseKeys,
          loose(key.slice(0, flap) + "d" + key.slice(flap + 1)),
          item,
        );
    }
  };
  register(e.roman);
  const nasal = e.r.normalize("NFD");
  if (/[̃͠]/u.test(nasal) && !e.roman.endsWith("n")) {
    // Internal nasal aliases before k/g are hints, not canonical readings.
    const key = latin(nasal.replace(/([aeiou]\u0304?)\u0303/giu, "$1n"));
    if (key !== e.roman && /n[kg]/.test(key))
      add(informal, key, { key, e, surface: e.w });
    else register(e.roman + "n");
  }
  // Index only spellings actually present on this lemma. No new forms or senses.
  if (e.p !== "noun" && e.p !== "verb") return;
  const verb = e.p === "verb";
  const root = verb ? e.n.replace(/(نا|ना)$/u, "") : e.n;
  if (verb && (root === e.n || !e.roman.endsWith("na"))) return;
  const base = verb ? e.roman.slice(0, -2) : e.roman;
  const endings = verb ? verbEndings : nounEndings;
  const forms = new Set(e.f.map(([w]) => norm(w)));
  for (const [, , , rows] of e.grid || [])
    for (const [, a, b] of rows)
      for (const w of [a, b]) {
        const value = norm(w);
        forms.add(value);
        if (verb && value.startsWith(root)) add(keys, value, e);
      }
  for (const surface of forms) {
    if (surface === e.n) continue;
    if (!verb) {
      // Changing stems need the original suffix as well as the observed one.
      // Register only if this Reader actually supplies the entire surface.
      for (const [ending, roman, suffixes] of nominalChanges[e.l]) {
        if (!root.endsWith(ending) || !base.endsWith(roman)) continue;
        const stem = root.slice(0, -ending.length);
        if (!surface.startsWith(stem)) continue;
        const tail = suffixes[surface.slice(stem.length)];
        if (tail) register(base.slice(0, -roman.length) + tail, surface);
      }
    }
    if (!surface.startsWith(root)) continue;
    const rest = surface.slice(root.length),
      split = rest.indexOf(" ");
    const suffix = split < 0 ? rest : rest.slice(0, split);
    const aux = split < 0 ? [""] : auxiliary.get(rest.slice(split + 1)) || [];
    for (const tail of endings.get(suffix) || [])
      for (const helper of aux)
        register(base + tail + (helper ? " " + helper : ""), surface);
  }
}
function endingMap(rows) {
  return new Map(
    rows.flatMap(([u, h, ...r]) => [
      [u, r],
      [h, r],
    ]),
  );
}
const auxiliary = endingMap([
  ["ہوں", "हूँ", "hun", "hu"],
  ["ہے", "है", "hai"],
  ["ہو", "हो", "ho"],
  ["ہیں", "हैं", "hain"],
  ["تھا", "था", "tha"],
  ["تھی", "थी", "thi"],
  ["تھے", "थे", "the"],
  ["تھیں", "थीं", "thin"],
]);
const nominalChanges = {
  hi: [
    ["ा", "a", { "े": "e", "ों": "on", "ो": "o", एँ: "aen", ओं: "aon" }],
    ["ी", "i", { "ियाँ": "iyan", "ियों": "iyon", "ियो": "iyo" }],
  ],
  ur: [
    ["ا", "a", { ے: "e", وں: "on", و: "o", ئیں: "aen", ؤں: "aon" }],
    ["ی", "i", { یاں: "iyan", یوں: "iyon", یو: "iyo" }],
  ],
};
const nounEndings = endingMap([
  ["یں", "ें", "en", "ain"],
  ["وں", "ों", "on"],
  ["اں", "ाँ", "an"],
  ["ات", "ात", "at"],
]);
const verbEndings = endingMap([
  ["تا", "ता", "ta"],
  ["تی", "ती", "ti"],
  ["تے", "ते", "te"],
  ["ا", "ा", "a"],
  ["ی", "ी", "i"],
  ["ے", "े", "e"],
  ["و", "ो", "o"],
  ["نا", "ना", "na"],
  ["نے", "ने", "ne"],
]);
// Translation-table readings are useful for variants, even where the Reader lacks an article.
function addTableReading([en, p, , l, w, , r]) {
  if (!r || !w || !["ur", "hi"].includes(l)) return;
  const key = latin(r);
  if (!/^[a-z]+(?:[ -][a-z]+)*$/u.test(key)) return;
  const e = { k: "tables", n: norm(w), l, w, r, p, s: [{ g: en }] };
  const item = { key, e, surface: w };
  add(romanKeys, key, item);
  add(looseKeys, loose(key), item);
}
let orderedRoman;
function prefixStart(key) {
  orderedRoman ??= [...romanKeys.keys()].sort();
  let low = 0,
    high = orderedRoman.length;
  while (low < high) {
    const mid = (low + high) >>> 1;
    if (orderedRoman[mid] < key) low = mid + 1;
    else high = mid;
  }
  return low;
}
// Probe the existing indexes instead of scanning every reading on a miss.
function editKeys(key, emit) {
  for (let i = 0; i <= key.length; i++) {
    const head = key.slice(0, i),
      rest = key.slice(i);
    if (rest) emit(head + rest.slice(1));
    if (rest.length > 1) emit(head + rest[1] + rest[0] + rest.slice(2));
    for (const c of "abcdefghijklmnopqrstuvwxyz -") {
      emit(head + c + rest);
      if (rest && rest[0] !== c) emit(head + c + rest.slice(1));
    }
  }
}
function romanCandidates(text, prefix = false, correct = false) {
  const key = latin(text);
  if (!key || key.length > 80) return [];
  const found = new Map();
  function take(items, rank) {
    for (const item of items || []) {
      const { e, surface } = item;
      if (
        !eligible(e) ||
        found.has(surface) ||
        (crossInput() &&
          e.k === "tables" &&
          !find(surface).some((a) => a.c.length))
      )
        continue;
      found.set(surface, { ...item, rank });
    }
  }
  take(romanKeys.get(key), 0);
  take(informal.get(key), 1);
  if (key.length >= 3) take(looseKeys.get(loose(key)), 1);
  if (prefix && key.length >= 2 && found.size < 5) {
    for (
      let i = prefixStart(key);
      i < orderedRoman.length && orderedRoman[i].startsWith(key);
      i++
    ) {
      take(romanKeys.get(orderedRoman[i]), 2);
      if (found.size >= 120) break;
    }
  }
  // Offer one-edit suggestions only after a miss. Never resolve them implicitly.
  if (correct && !found.size && /^[a-z -]{3,28}$/.test(key)) {
    // For short keys only suggest a missing internal vowel or aspiration.
    for (let i = 1; i < key.length; i++) {
      for (const c of "aiueoh") {
        const candidate = key.slice(0, i) + c + key.slice(i);
        take(romanKeys.get(candidate), 3);
      }
    }
    if (key.length >= 5) editKeys(key, (k) => take(romanKeys.get(k), 3));
    // Two long vowel letters split by a mistyped character may normalize
    // only after deletion. Keep these behind all single-edit candidates.
    if (key.length >= 4)
      for (let i = 1; i < key.length - 1; i++) {
        if (key[i - 1] === key[i + 1] && "aiuoe".includes(key[i - 1]))
          take(romanKeys.get(latin(key.slice(0, i) + key.slice(i + 1))), 4);
      }
  }
  return [...found.values()].sort(
    (a, b) =>
      a.rank - b.rank ||
      // Keep nasal endings ahead of the shorter vocative when typed.
      (a.rank === 1 && key.endsWith("n")
        ? Number(b.key.endsWith("n")) - Number(a.key.endsWith("n"))
        : 0) ||
      frequencyOrder(a.e.w, b.e.w) ||
      a.key.length - b.key.length,
  );
}
function romanButton({ e, surface, rank }) {
  return result({
    ...e,
    w: surface,
    r:
      (surface === e.w ? e.r : e.w + (e.r ? " · " + e.r : "")) +
      (rank === 1 ? " · approximate" : ""),
  });
}
function offerRoman(text) {
  const en = englishSuggestions(text);
  if (
    !romanInput() &&
    (direction.value || tableRows(tables, norm(text)).length)
  )
    return en;
  const options = romanCandidates(text, romanInput())
    .slice(0, 5)
    .map(romanButton)
    .join("");
  return romanInput() ? options : options + en;
}
function resolveLookup() {
  lookup = query;
  preferredEntry = null;
  interpretation = "";
  if (!query || !["sent", "word"].includes(mode)) return;
  const n = norm(query);
  let list = [];
  if (nativeScript.test(query)) {
    if (find(query).length || tableRows(byTarget, n).length) return;
    const medial = n.replace(/ے(?=[ء-ے])/gu, "ی");
    const candidates = [...(variants.get(variant(n)) || [])];
    if (nativeAliases.has(n)) {
      const alias = norm(nativeAliases.get(n));
      candidates.push(...find(alias).filter((e) => e.n === alias));
    }
    if (medial !== n)
      candidates.push(...find(medial).filter((e) => e.n === medial));
    list = unique(candidates.filter(eligible)).map((e) => ({
      e,
      surface: e.w,
      rank: 0,
    }));
  } else {
    if (
      !romanInput() &&
      (direction.value ||
        tableRows(tables, n).length ||
        reverseHits(n).some((h) => h.score < 3) ||
        baseWords(n).length)
    )
      return;
    list = romanCandidates(query);
    if (!list.length && mode === "sent" && !romanInput()) return;
    if (!list.length && romanInput()) {
      const suggestions = romanCandidates(query, false, true).slice(0, 5);
      interpretation =
        '<p class="notice">No matching Roman ' +
        L[lang.value] +
        " spelling. Try a different spelling or switch the search direction.</p>" +
        (suggestions.length
          ? '<section class="card corrections"><h3>Did you mean…</h3>' +
            suggestions.map(romanButton).join("") +
            "</section>"
          : "");
    }
  }
  if (!list.length) return;
  const best = list[0];
  lookup = best.surface;
  preferredEntry = best.e;
  interpretation =
    '<section class="notice"><div>' +
    (nativeScript.test(query)
      ? "Similar spelling"
      : best.rank
        ? "Approximate reading"
        : "Reading") +
    " · " +
    tag(lookup, best.e.l) +
    " " +
    esc(best.e.r) +
    "</div>" +
    (list.length > 1
      ? '<div class="alternates">Also possible ' +
        list
          .slice(1, 5)
          .map(({ e, surface }) => jump(surface, e.l, e.s[0].g.slice(0, 35)))
          .join("") +
        "</div>"
      : "") +
    "</section>";
}
// A linked spelling can have several senses. Keep the target gloss and its source.
function linkedTargets(e) {
  const targets = e.c.flatMap((w) =>
    [...(keys.get(norm(w)) || [])].filter(
      (a) =>
        a.l !== e.l &&
        a.n === norm(w) &&
        enabled(a) &&
        ["Reader", "Hindi"].includes(a.k),
    ),
  );
  const glosses = (s) =>
    s.g
      .toLowerCase()
      .split(/[,;]/)
      .map((x) => x.trim())
      .filter(Boolean);
  const gender = (a) =>
    new Set(
      a.s
        .flatMap((s) => s.q)
        .filter((q) => ["masculine", "feminine"].includes(q)),
    );
  const compatible = (t) =>
    t.p === e.p &&
    (!gender(t).size ||
      !gender(e).size ||
      [...gender(e)].some((g) => gender(t).has(g)));
  const words = new Set(e.s.flatMap(glosses));
  return targets.map((t) => ({
    t,
    shared: compatible(t)
      ? t.s.filter((s) => glosses(s).some((g) => words.has(g)))
      : [],
  }));
}
function crossResults() {
  const source = find(lookup).filter(
    (e) => e.k === "Reader" || e.k === "Hindi",
  );
  const seen = new Set();
  const linked = source.flatMap((e) =>
    linkedTargets(e).map(({ t, shared }) => ({ e, t, shared })),
  );
  const rows = linked
    .sort((a, b) => b.shared.length - a.shared.length)
    .filter(({ t }) => {
      if (seen.has(t)) return false;
      seen.add(t);
      return true;
    });
  const target = targetLanguage();
  const sharedRows = rows.filter(({ shared }) => shared.length);
  const selected = sharedRows.length ? sharedRows : rows;
  return (
    '<section class="card cross"><div class="kicker">' +
    L[lang.value] +
    " → " +
    L[target] +
    "</div><h2>" +
    tag(lookup, lang.value) +
    "</h2>" +
    (selected.length
      ? selected
          .map(
            ({ e, t, shared }) =>
              '<div class="pair">' +
              jump(t.w, t.l, shared.length ? t.r : L[t.l]) +
              "<div>" +
              esc(shared.length ? shared.map((s) => s.g).join(" · ") : t.r) +
              "<small>" +
              (shared.length
                ? "Shared gloss"
                : "Linked spelling only · meaning may differ") +
              " · " +
              url(t.s[0].u, "Wiktionary · " + L[t.l]) +
              "</small></div></div>",
          )
          .join("")
      : "<p>No direct spelling link in enabled readers. Try the English meanings.</p>") +
    '<button data-native="' +
    lang.value +
    '">See ' +
    L[lang.value] +
    " entry →</button></section>"
  );
}
