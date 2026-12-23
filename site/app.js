"use strict";
const $ = (s) => document.getElementById(s),
  q = $("q"),
  out = $("out"),
  sg = $("suggest");
const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => "&#" + c.charCodeAt(0) + ";");
const icons = {
  saved: "M5 4a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v17l-7-5-7 5Z",
  sources:
    "M3 6h4m4 0h10M3 18h10m4 0h4M3 12h10m4 0h4M7 4v4h4V4Zm6 6v4h4v-4Zm0 6v4h4v-4Z",
  go: "M17 17l5 5M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0",
};
const icon = (k) =>
  '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.7" aria-hidden="true"><path d="' +
  icons[k] +
  '"/></svg>';
for (const [id, title] of Object.entries({
  saved: "Saved",
  sources: "Sources",
  go: "Search",
})) {
  $(id).innerHTML =
    icon(id) + (id === "go" ? "" : "<span>" + title + "</span>");
  $(id).setAttribute("aria-label", title);
}
const L = { ur: "Urdu", hi: "Hindi" },
  other = (l) => (l === "ur" ? "hi" : "ur");
const norm = (t) =>
  t
    .normalize("NFC")
    .replace(/[ـً-ْٰ٘\u200b-\u200f\ufeff]/gu, "")
    .replaceAll("ك", "ک")
    .replaceAll("ي", "ی")
    .replaceAll("ه", "ہ")
    .toLowerCase()
    .trim()
    .replace(/\s+/g, " ");
const latin = (t) =>
  norm(t)
    .replaceAll("ś", "sh")
    .replaceAll("ṣ", "sh")
    .replaceAll("x", "kh")
    .replaceAll("č", "ch")
    .replaceAll("ġ", "gh")
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replace(/['’ʿ]/g, "")
    .replace(
      /aa|ii|uu|ee|oo/g,
      (v) => ({ aa: "a", ii: "i", uu: "u", ee: "i", oo: "u" })[v],
    );
const tag = (w, l) => '<bdi lang="' + l + '">' + esc(w) + "</bdi>";
const jump = (w, l, desc = "") =>
  '<button class="row" data-word="' +
  esc(w) +
  '">' +
  tag(w, l) +
  "<small>" +
  esc(desc) +
  " ↗</small></button>";
const url = (href, label) =>
  /^https:\/\//.test(href)
    ? '<a href="' +
      esc(href) +
      '" target="_blank" rel="noopener noreferrer">' +
      esc(label) +
      " ↗</a>"
    : esc(label);
const keys = new Map(),
  related = new Map(),
  samples = [];
let entries,
  db,
  mode = "word",
  query = "",
  limit = 25,
  selection = -1,
  saved = [],
  settings = {
    Reader: true,
    Hindi: true,
    hidden: [],
    order: [],
    tables: true,
    frequency: true,
    Extended: false,
    Selected: true,
    Editorial: false,
    Terminology: true,
    examples: true,
    parallel: false,
    wiki: false,
    romanization: true,
    translations: true,
    history: false,
    naskh: false,
  };
function add(map, key, e) {
  if (key) {
    if (!map.has(key)) map.set(key, new Set());
    map.get(key).add(e);
  }
}
function enabled(e) {
  return e.k.startsWith("Extended")
    ? settings.Extended
    : e.k in settings
      ? settings[e.k]
      : true;
}
function eligible(e) {
  return enabled(e) && (!lang.value || lang.value === e.l);
}
function index() {
  for (const e of entries) {
    e.n = norm(e.w);
    e.roman = latin(e.r);
    addSpelling(e);
    add(keys, e.n, e);
    for (const [surface] of e.f) add(keys, norm(surface), e);
    if (e.w.includes(" "))
      for (const part of e.n.split(" ")) add(related, part, e);
    for (const sense of e.s)
      for (const x of sense.x)
        samples.push({
          e,
          sense,
          x,
        });
  }
}
function find(t, prefix = false) {
  const n = norm(t),
    hits = keys.get(n) || [];
  let a = [...hits]
    .filter(eligible)
    .sort((a, b) => Number(b.n === n) - Number(a.n === n));
  if (prefix && n) {
    const seen = new Set(a.map((e) => e.w));
    for (const e of entries) {
      if (a.length > 300) break;
      if (eligible(e) && !seen.has(e.w) && e.n.startsWith(n)) {
        a.push(e);
        seen.add(e.w);
      }
    }
  }
  return a;
}
function unique(a) {
  const first = new Map();
  for (const e of a) if (!first.has(e.w)) first.set(e.w, e);
  return [...first.values()];
}
function result(e) {
  return (
    '<button class="result" data-word="' +
    esc(e.w) +
    '">' +
    tag(e.w, e.l) +
    "<small>" +
    L[e.l] +
    (e.r ? " · " + esc(e.r) : "") +
    " · " +
    esc(e.s[0].g.slice(0, 72)) +
    (e.k === "Editorial"
      ? " · AI-assisted"
      : e.k.startsWith("Extended")
        ? " · " + esc(e.s[0].b)
        : "") +
    "</small></button>"
  );
}
function readable(text) {
  return text
    .split(/([\p{L}\p{M}\u200c\u200d]+)/u)
    .map((part, i) => {
      if (
        i % 2 === 0 ||
        !/[\u0600-\u06ff\u0900-\u097f]/u.test(part) ||
        ![...(keys.get(norm(part)) || [])].some(enabled)
      )
        return esc(part);
      return (
        '<button class="token" data-word="' +
        esc(part) +
        '">' +
        esc(part) +
        "</button>"
      );
    })
    .join("");
}
function translation(t) {
  return settings.translations
    ? esc(t)
    : "<details><summary>Show translation</summary>" + esc(t) + "</details>";
}
function sample(e, x) {
  const [t, en, r, offsets, labels] = x;
  let text = "",
    i = 0,
    chars = Array.from(t);
  for (const [a, b] of offsets) {
    text +=
      readable(chars.slice(i, a).join("")) +
      "<mark>" +
      readable(chars.slice(a, b).join("")) +
      "</mark>";
    i = b;
  }
  return (
    '<div class="sample"><p lang="' +
    e.l +
    '" dir="auto">' +
    text +
    readable(chars.slice(i).join("")) +
    "</p>" +
    (r && settings.romanization ? "<em>" + esc(r) + "</em>" : "") +
    (labels.length ? "<small>" + esc(labels.join(", ")) + "</small> " : "") +
    translation(en) +
    "</div>"
  );
}
function credit(e, s) {
  if (e.k === "Selected")
    return (
      '<div class="meta">English entry lists this spelling · AI-assisted selection · ' +
      url(s.u, "Urdu Wiktionary · " + s.i) +
      "</div>"
    );
  let title =
    e.k === "Terminology"
      ? "Unicode CLDR 47 · " + s.i
      : s.u
        ? "Wiktionary · " + L[s.t]
        : "";
  let type =
    e.k === "Editorial"
      ? s.m + " · review pending"
      : e.k.startsWith("Extended")
        ? s.b
        : "";
  return (
    '<div class="meta">' +
    (type ? '<span class="tag">' + esc(type) + "</span>" : "") +
    (s.t !== e.l ? tag(s.a, s.t) : "") +
    url(s.u, title) +
    (e.k === "Editorial" && !s.u ? "<small>" + esc(s.i) + "</small>" : "") +
    "</div>"
  );
}
function commonLabels(e) {
  if (!["Reader", "Hindi"].includes(e.k)) return [];
  return e.s[0].q.filter(
    (label) =>
      [
        "masculine",
        "feminine",
        "transitive",
        "intransitive",
        "indeclinable",
      ].includes(label) && e.s.every((s) => s.q.includes(label)),
  );
}
function entry(e) {
  const marked = saved.includes(e.w),
    match = e.f.find(([f]) => norm(f) === norm(lookup) && e.n !== norm(lookup));
  const title =
    {
      Reader: "Urdu Reader",
      Hindi: "Hindi Reader",
      Terminology: "Urdu Terminology",
      Selected: "Selected Urdu Wiktionary links",
      Editorial: "Urdu Editorial",
    }[e.k] || "Hindustani Extended";
  return (
    '<article class="card"><div class="identity"><div class="kicker">' +
    title +
    frequencyLabel(e.w, true) +
    '</div><div class="head"><h1 dir="auto" lang="' +
    e.l +
    '">' +
    esc(e.w) +
    '</h1><span class="roman">' +
    esc(e.r) +
    '</span><span class="pos">' +
    esc([e.p, ...commonLabels(e)].join(" · ")) +
    '</span><button aria-label="' +
    (marked ? "Remove bookmark" : "Save word") +
    '" class="mark spacer ' +
    (marked ? "on" : "") +
    '" data-mark="' +
    esc(e.w) +
    '">' +
    icon("saved") +
    "</button></div>" +
    (match
      ? '<p class="note">' + tag(match[0], e.l) + " · " + esc(match[1]) + "</p>"
      : "") +
    (e.c.length
      ? '<div class="counterpart">Linked ' +
        L[other(e.l)] +
        " " +
        e.c
          .map(
            (w) =>
              '<button data-word="' +
              esc(w) +
              '">' +
              tag(w, other(e.l)) +
              "</button>",
          )
          .join("") +
        "</div>"
      : "") +
    '</div><button class="recall" aria-pressed="false">Hide meanings</button>' +
    inlineSenses(e) +
    notesFor(e) +
    paradigm(e) +
    "</article>"
  );
}
function aside(e) {
  const card = (t, content) =>
    content
      ? '<section class="card"><h3>' + t + "</h3>" + content + "</section>"
      : "";
  const forms = new Map();
  for (const [surface, analysis] of e.f) {
    const n = norm(surface);
    if (n === e.n) continue;
    add(forms, n, analysis);
  }
  const list = [...forms].map(([w, t]) => jump(w, e.l, [...t].join(" · ")));
  const fold = (arr) =>
    arr.slice(0, 5).join("") +
    (arr.length > 5
      ? "<details><summary>Show " +
        (arr.length - 5) +
        " more</summary>" +
        arr.slice(5).join("") +
        "</details>"
      : "");
  const phrases = unique([...(related.get(e.n) || [])].filter(enabled));
  return (
    "<aside>" +
    linkedExamples(e) +
    card(e.grid ? "Lookup spellings" : "Word forms", fold(list)) +
    card(
      "Expressions",
      fold(
        phrases.map((a) =>
          jump(
            a.w,
            a.l,
            (a.k === "Editorial" ? "AI-assisted · " : "") +
              a.s[0].g.slice(0, 48),
          ),
        ),
      ),
    ) +
    card(
      "Explore",
      '<button class="row" data-sentence="' +
        esc(e.w) +
        '">Search sentences <span>→</span></button><button class="row" data-settings>Choose sources <span>→</span></button>',
    ) +
    "</aside>"
  );
}
/*ENGLISH*/
/*SOURCES*/
/*PARADIGMS*/
function readerResults(a = find(lookup), withAside = true) {
  if (!a.length) {
    let near = unique(find(lookup, true)).sort(searchSort).slice(0, 5);
    const close = nearby(lookup).filter((e) => !near.some((x) => x.n === e.n));
    return (
      '<div class="card"><h2>No exact match in active dictionaries for ' +
      esc(query) +
      '</h2><p class="note">Check the spelling, language or enabled sources.</p><button data-settings>Choose sources →</button>' +
      (close.length
        ? "<h3>Check the spelling</h3>" + close.map(result).join("")
        : "") +
      (near.length ? "<h3>Starts with your search</h3>" : "") +
      near.map(result).join("") +
      "</div>"
    );
  }
  const same = a.filter((e) => e.n === norm(lookup)).slice(0, limit);
  const navigator =
    same.length > 1 && ["Reader", "Hindi"].includes(a[0].k)
      ? '<nav class="homographs" aria-label="Entries for this spelling">' +
        same
          .map(
            (e, i) =>
              '<button data-entry="' +
              i +
              '"><span>' +
              esc(e.p) +
              "</span> " +
              esc(e.s[0].g.split(/[,;]/)[0].slice(0, 36)) +
              "</button>",
          )
          .join("") +
        "</nav>"
      : "";
  let first = unique(a);
  let choices =
    first.length > 1
      ? a[0].n === norm(lookup)
        ? '<details class="card matchList"><summary>Other matches · ' +
          (first.length - 1) +
          "</summary>" +
          first.slice(1).map(result).join("") +
          "</details>"
        : '<section class="card"><h2>Matching words</h2>' +
          first.map(result).join("") +
          "</section>"
      : "";
  return (
    '<div class="grid"><div class="stack">' +
    navigator +
    choices +
    a.slice(0, limit).map(entry).join("") +
    more(a.length) +
    "</div>" +
    (withAside ? aside(a[0]) : "") +
    "</div>"
  );
}
function more(n) {
  return n > limit ? '<button class="more">Show more ↓</button>' : "";
}
/*DIRECTIONS*/
/*READER*/
/*PAGES*/
/*READING*/
/*SENTENCES*/
function applyLayout() {
  document.body.dataset.design = settings.layout || "compact";
  for (const b of document.querySelectorAll("[data-layout]"))
    b.setAttribute(
      "aria-pressed",
      String(b.dataset.layout === document.body.dataset.design),
    );
}
function render() {
  document.body.classList.toggle("home", mode === "home");
  applyTypeface();
  applyLayout();
  resolveLookup();
  setSearchScript();
  sharePage();
  closeSuggestions();
  for (const id of ["word", "sent", "saved"])
    $(id).classList.toggle("active", mode === id);
  q.placeholder =
    mode === "sent"
      ? "Search sentences and translations…"
      : romanInput()
        ? "Search " + L[lang.value] + " or Roman " + L[lang.value] + "…"
        : direction.value
          ? "Search English…"
          : "Search English, Urdu, Hindi or romanization…";
  localizeControls();
  document.title = (query ? query + " · " : "") + "Lafz";
  out.innerHTML =
    mode === "home"
      ? home()
      : mode === "sent"
        ? interpretation +
          (romanInput() && query && !nativeScript.test(lookup)
            ? ""
            : sentences())
        : mode === "saved"
          ? '<div class="card"><h2>Saved words</h2>' +
            (saved.length
              ? saved
                  .map((w) =>
                    jump(w, /[\u0900-\u097f]/u.test(w) ? "hi" : "ur", "Open"),
                  )
                  .join("")
              : "Save words with the bookmark beside each entry.") +
            "</div>" +
            historyList()
          : interpretation +
            (romanInput() && !nativeScript.test(lookup)
              ? ""
              : crossInput()
                ? crossResults()
                : dictionary());
  $("announcement").textContent =
    mode === "home"
      ? "Dictionary ready"
      : mode === "saved"
        ? "Saved words"
        : (mode === "sent" ? "Sentences" : "Dictionary") +
          (query ? " · " + query : "");
  readingLinks();
  if (mode === "sent") restoreCell();
}
function route() {
  let [view, part] = currentPage();
  mode = ["home", "word", "saved", "sent"].includes(view) ? view : "word";
  try {
    query = decodeURIComponent(part);
  } catch {
    query = "";
  }
  if (!query && mode === "word") mode = "home";
  q.value = query;
  recordLookup();
  limit = 25;
  render();
  scrollTo(0, 0);
  if (mode !== "sent") restoreCell();
}
function go(view, t = "") {
  const target = destination(view, t);
  if (online) {
    if (location.pathname + location.search !== target || location.hash)
      history.pushState(null, "", target);
    route();
  } else if (location.hash === target) route();
  else location.hash = target;
}
function remember() {
  try {
    localStorage.setItem(
      "lafz-" + db.profile,
      JSON.stringify({ settings, saved, recent }),
    );
  } catch {}
}
function focusSection(id) {
  const target = $(id);
  target.tabIndex = -1;
  target.focus({ preventScroll: true });
  target.scrollIntoView({ block: "start" });
}
function panel() {
  const choices = {
    examples: "Wiktionary usage examples",
  };
  if (db.profile === "local")
    Object.assign(choices, {
      parallel: "Tatoeba · direct sentence pairs",
      ...(db.wiki.length || packs?.wiki
        ? { wiki: "Wikipedia · original sentences without translations" }
        : {}),
    });
  $("inside").innerHTML =
    '<h2>Sources</h2><div class="jump-prefs"><button data-jump="dictionaries">Dictionaries</button><button data-jump="example-options">Examples</button><button data-jump="preferences">Reading</button><button data-jump="licenses">Credits</button></div>' +
    (db.profile === "local"
      ? '<p class="archives">Platts · 1884 &nbsp; <a target="_blank" rel="noopener" href="Platts-finder.html">Search scans ↗</a> &nbsp; <a target="_blank" rel="noopener" href="community/Platts-review-17.html">Review drafts ↗</a></p>'
      : "") +
    sourcePanel() +
    Object.entries(choices)
      .map(
        ([k, label]) =>
          '<label><input type="checkbox" data-set="' +
          k +
          '" ' +
          (settings[k] ? "checked" : "") +
          ">" +
          label +
          "</label>",
      )
      .join("") +
    '<h3 id="preferences">Reading preferences</h3>' +
    localePicker() +
    scriptSettings() +
    Object.entries({
      history: "Keep my last 10 dictionary searches on this device",
      frequency: "Use Wikipedia frequency for ranking and show ranks",
      romanization: "Show example Romanization",
      translations: "Show translations immediately",
    })
      .map(
        ([k, label]) =>
          '<label><input type="checkbox" data-set="' +
          k +
          '" ' +
          (settings[k] ? "checked" : "") +
          ">" +
          label +
          "</label>",
      )
      .join("") +
    '<h3 id="licenses">Sources and licenses</h3>' +
    "<details><summary>Noto fonts · SIL Open Font License</summary><pre>" +
    esc(fontLicenses) +
    "</pre></details>" +
    (exceptions.license
      ? "<details><summary>English word forms · WordNet 3.0</summary><pre>" +
        esc(exceptions.license) +
        "</pre></details>"
      : "") +
    "<p>English tables list translations by sense. Auto checks English first, then tries romanization. Choose Urdu or Hindi as the input to force a Roman reading. Related spelling links can have different meanings. Base-word suggestions use spelling rules and available WordNet exceptions. Within a sense, uncommon labels sort later. Matching Reader glosses, Wikipedia rank and dictionary examples help break ties. Lower ranks mean more occurrences of the spelling across all senses. Wikipedia favors names and encyclopedic topics. Ranks appear for single words in five or more articles within the first 100,000 ranks.</p>" +
    "<p>Frequency · Urdu and Hindi Wikipedia contributors, November 2023. Normalized token counts from " +
    url(
      "https://huggingface.co/datasets/wikimedia/wikipedia",
      "Wikimedia snapshots",
    ) +
    " · " +
    url("https://creativecommons.org/licenses/by-sa/4.0/", "CC BY-SA") +
    ".</p>" +
    "<p>Definitions and usage examples from English Wiktionary contributors via " +
    url("https://kaikki.org/", "Kaikki / Wiktextract") +
    ". See each article’s history for credits. Selected, normalized and reformatted under " +
    url("https://creativecommons.org/licenses/by-sa/4.0/", "CC BY-SA 4.0") +
    ". Form labels are drawn from dictionary tables and links. Generated spellings are unverified cross-script matches.</p>" +
    (db.profile === "local"
      ? "<p>Wikipedia excerpts are selected for exact spellings, without translation or sense verification. Each links to the article and its history. Additional Wiktionary extracts are experimental. AI screening withheld some doubtful pairs and flagged others for context. Selected Links reverses explicit labels in English entries on Urdu Wiktionary. AI assisted with selection and project form links. No meanings were generated for that collection. Each links to its source article or revision. Credits and share-alike terms above apply subject to source exceptions. Platts scans are separate historical research drafts. Editorial definitions and gloss adaptations were written with AI assistance and await speaker review. This preview also includes project form links. Tatoeba pairs credit each contributor and link to both sentences. They are text matches without verified sense alignment. " +
        url("https://creativecommons.org/licenses/by/2.0/fr/", "CC BY 2.0 FR") +
        "</p>"
      : "") +
    "<details><summary>Unicode CLDR 47 notice</summary><pre>" +
    esc(db.notice) +
    "</pre></details><p>Preview · bookmarks and preferences stay in this browser when storage is available.</p>";
  if (!$("panel").open) $("panel").showModal();
  $("panel").scrollTop = 0;
}
function closeSuggestions() {
  sg.hidden = true;
  selection = -1;
  q.setAttribute("aria-expanded", "false");
  q.removeAttribute("aria-activedescendant");
}
function suggest() {
  selection = -1;
  setSearchScript();
  sg.innerHTML =
    q.value.trim() && mode !== "sent"
      ? !nativeScript.test(q.value)
        ? offerRoman(q.value)
        : unique(find(q.value, true))
            .sort(searchSort)
            .slice(0, 5)
            .map(result)
            .join("")
      : "";
  // An implicit form submission must never click the first suggestion.
  for (const [index, option] of [...sg.children].entries()) {
    option.type = "button";
    option.id = "option-" + index;
    option.tabIndex = -1;
    option.setAttribute("role", "option");
    option.setAttribute("aria-selected", "false");
  }
  q.removeAttribute("aria-activedescendant");
  q.setAttribute("aria-expanded", String(!!sg.innerHTML));
  sg.hidden = !sg.innerHTML;
}
function decodePayload(text) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(text);
  // Avoid a transient array of tens of millions of boxed values.
  const raw = atob(text),
    bytes = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
  return bytes;
}
async function start() {
  if (online) db = await loadPack("core");
  else {
    const bytes = decodePayload($("data").textContent.trim());
    $("data").remove();
    db = await new Response(
      new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip")),
    ).json();
  }
  entries = db.entries;
  index();
  englishIndex();
  try {
    const prior = JSON.parse(localStorage.getItem("lafz-" + db.profile));
    if (prior) {
      const strings = (xs) =>
        Array.isArray(xs) ? xs.filter((x) => typeof x === "string") : [];
      saved = strings(prior.saved);
      const prefs = prior.settings || {};
      for (const k of [...Object.keys(settings), ...Object.keys(shelf)]) {
        if (typeof prefs[k] === "boolean" && !Array.isArray(settings[k]))
          settings[k] = prefs[k];
      }
      for (const k of ["hidden", "order"]) settings[k] = strings(prefs[k]);
      for (const k of ["locale", "direction", "layout"])
        if (typeof prefs[k] === "string") settings[k] = prefs[k];
      if (settings.history && Array.isArray(prior.recent))
        recent = prior.recent.filter((x) => typeof x === "string").slice(0, 10);
    }
  } catch {}
  for (const k of ["wiki", "parallel"])
    if (settings[k] && !(await examplesReady(k))) settings[k] = false;
  prepareShelf();
  const design = new URLSearchParams(location.search).get("design");
  if (["modern", "study", "reference", "compact"].includes(design))
    settings.layout = design;
  $("swap").onclick = switchDirection;
  for (const button of document.querySelectorAll("[data-layout]"))
    button.onclick = () => {
      settings.layout = button.dataset.layout;
      remember();
      applyLayout();
      if (new URLSearchParams(location.search).has("design")) {
        const link = new URL(location.href);
        link.searchParams.set("design", settings.layout);
        history.replaceState(null, "", link);
      }
    };
  q.disabled = false;
  $("sources").onclick = panel;
  $("credits").onclick = () => {
    panel();
    focusSection("licenses");
  };
  $("close").onclick = () => $("panel").close();
  $("word").onclick = () => go("word", originCell?.query || q.value.trim());
  $("sent").onclick = () => go("sent", q.value.trim());
  $("saved").onclick = () => go("saved");
  $("search").onsubmit = (ev) => {
    ev.preventDefault();
    if (selection >= 0 && !sg.hidden) sg.children[selection].click();
    else {
      adaptDirection(q.value);
      go(mode === "sent" ? "sent" : "word", q.value.trim());
    }
  };
  $("clear").onclick = () => {
    q.value = "";
    q.focus();
    suggest();
  };
  direction.onchange = () => {
    setDirection(direction.value);
    const script = scriptOf(q.value);
    changeDirection(
      script !== "en" && lang.value && script !== lang.value
        ? ""
        : q.value.trim(),
    );
  };
  out.onchange = (ev) => {
    if (ev.target.id === "match-mode") {
      matchMode = ev.target.value;
      history.replaceState(null, "", destination("sent", query));
      limit = 25;
      render();
    }
  };
  q.oninput = suggest;
  q.onkeydown = (ev) => {
    if (ev.isComposing) return;
    if (ev.key === "Escape" || ev.key === "Tab") {
      closeSuggestions();
      selection = -1;
    }
    if (!sg.hidden && ["ArrowUp", "ArrowDown"].includes(ev.key)) {
      ev.preventDefault();
      if (selection === -1 && ev.key === "ArrowUp") selection = 0;
      selection =
        (selection + (ev.key === "ArrowDown" ? 1 : -1) + sg.children.length) %
        sg.children.length;
      [...sg.children].forEach((b, i) => {
        b.classList.toggle("focus", i === selection);
        b.setAttribute("aria-selected", String(i === selection));
      });
      q.setAttribute("aria-activedescendant", sg.children[selection].id);
      sg.children[selection].scrollIntoView({ block: "nearest" });
    }
  };
  document.addEventListener("click", async (ev) => {
    const a = ev.target.closest("a");
    if (
      online &&
      a &&
      !ev.ctrlKey &&
      !ev.metaKey &&
      !ev.shiftKey &&
      !ev.altKey &&
      a.origin === location.origin &&
      a.target !== "_blank"
    ) {
      ev.preventDefault();
      history.pushState(null, "", a.hash === "#home" ? "/" : a.href);
      route();
      return;
    }
    const b = ev.target.closest("button");
    if (!ev.target.closest(".field")) closeSuggestions();
    if (!b) return;
    if (b.dataset.entry !== undefined) {
      const card = b.closest(".stack").querySelectorAll("article.card")[
        Number(b.dataset.entry)
      ];
      if (card) {
        card.tabIndex = -1;
        card.focus({ preventScroll: true });
        card.scrollIntoView({ block: "start" });
      }
      return;
    }
    if (b.classList.contains("recall")) {
      const hidden = b.closest("article").classList.toggle("concealed");
      b.textContent = hidden ? "Reveal meanings" : "Hide meanings";
      b.setAttribute("aria-pressed", String(hidden));
      return;
    }
    if ("wiki" in b.dataset) {
      const at = [...out.querySelectorAll(".paradigm")].indexOf(
        b.closest(".paradigm"),
      );
      if (!(await examplesReady("wiki"))) return;
      settings.wiki = true;
      remember();
      render();
      const section = out.querySelectorAll(".paradigm")[at];
      if (section) {
        section.open = true;
        section.scrollIntoView({ block: "start" });
      }
      return;
    }
    if ("forget" in b.dataset) {
      recent = [];
      remember();
      render();
      return;
    }
    if (b.dataset.jump) {
      focusSection(b.dataset.jump);
      return;
    }
    if (b.dataset.move) return moveSource(b);
    if (b.dataset.native) {
      setDirection(b.dataset.native + "-en");
      go("word", lookup);
      return;
    }
    if (b.dataset.english) {
      if (romanInput()) setDirection(lang.value);
      closeSuggestions();
      go("word", b.dataset.english);
    }
    if (b.dataset.word) {
      closeSuggestions();
      const l = scriptOf(b.dataset.word);
      if (direction.value && (!sg.contains(b) || !crossInput())) {
        if (l === "en") setDirection(lang.value);
        else setDirection(l + "-en");
      }
      go("word", b.dataset.word);
    }
    if (b.dataset.sentence) followExamples(b);
    if ("settings" in b.dataset) panel();
    if (b.dataset.mark) {
      const w = b.dataset.mark;
      saved = saved.includes(w) ? saved.filter((a) => a !== w) : [w, ...saved];
      remember();
      render();
    }
    if (b.classList.contains("more")) {
      limit += 25;
      render();
    }
  });
  $("inside").onchange = async (ev) => {
    if (ev.target.id === "locale") {
      settings.locale = ev.target.value;
      remember();
      render();
      return;
    }
    if (ev.target.dataset.visibility) return changeShelf(ev.target);
    if (ev.target.dataset.set) {
      const el = ev.target;
      if (["wiki", "parallel"].includes(el.dataset.set) && el.checked) {
        el.disabled = true;
        el.checked = await examplesReady(el.dataset.set);
        el.disabled = false;
      }
      settings[el.dataset.set] = el.checked;
      if (!settings.history) recent = [];
      remember();
      render();
    }
  };
  if (online) {
    window.onpopstate = route;
    for (const a of document.querySelectorAll('a[href="#home"]')) a.href = "/";
  } else window.onhashchange = route;
  route();
}
// Keep slow or failed first visits actionable without leaking exception details.
const startupControls = document.querySelectorAll(
  "header button, #search button, #language, [data-layout], #credits",
);
for (const control of startupControls) control.disabled = true;
const slowStart = setTimeout(() => {
  if ($("loading"))
    $("loading").textContent = online
      ? "Still loading… The first visit downloads the dictionary so you can search on this device."
      : "Preparing the search index…";
}, 1800);
start()
  .then(() => {
    // setDirection already manages the swap button.
    for (const control of startupControls)
      if (control.id !== "swap") control.disabled = false;
  })
  .catch((error) => {
    q.disabled = true;
    out.innerHTML =
      '<p role="alert">Could not open the dictionary. ' +
      (online
        ? "Check your connection and try again."
        : "Use a current browser and a complete copy of the file.") +
      '</p><button id="retry" type="button">Try again</button>';
    $("retry").onclick = () => location.reload();
    console.error(error);
  })
  .finally(() => clearTimeout(slowStart));
