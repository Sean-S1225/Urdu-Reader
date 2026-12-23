// Reading details are attached only to aligned native entries during extraction.
const fontLicenses = /*LICENSES*/ null;
const noteCache = new Map();
async function loadNotes(id) {
  if (!online) return db.notes[id];
  const name = "notes" + (id % 32);
  if (!noteCache.has(name))
    noteCache.set(
      name,
      loadPack(name).catch((err) => {
        noteCache.delete(name);
        throw err;
      }),
    );
  return (await noteCache.get(name))[id];
}
function noteContent(info) {
  const sections = [];
  if (info.ipa)
    sections.push(
      "<h4>Pronunciation · IPA</h4>" +
        info.ipa
          .map(
            ([ipa, labels]) =>
              "<p><bdi>" +
              esc(ipa) +
              "</bdi> <small>" +
              esc(labels) +
              "</small></p>",
          )
          .join(""),
    );
  if (info.audio)
    sections.push(
      url(
        "https://commons.wikimedia.org/wiki/File:" +
          encodeURIComponent(info.audio),
        "Recording and credits on Wikimedia Commons",
      ),
    );
  if (info.origin)
    sections.push(
      '<h4>Word origin</h4><p dir="auto">' + esc(info.origin) + "</p>",
    );
  for (const k of ["related", "derived"]) {
    if (!info[k]) continue;
    sections.push(
      "<h4>" +
        (k === "related" ? "Related words" : "Derived words") +
        "</h4><div class=family>" +
        info[k]
          .map((w) =>
            find(w).length
              ? '<button data-word="' +
                esc(w) +
                '">' +
                tag(w, info.l) +
                "</button>"
              : tag(w, info.l),
          )
          .join("") +
        "</div>",
    );
  }
  return (
    sections.join("") +
    "<p class=attribution>" +
    url(info.url, "English Wiktionary · " + L[info.l]) +
    "</p>"
  );
}
out.addEventListener(
  "toggle",
  async (ev) => {
    const el = ev.target;
    if (!el.open || !el.matches("[data-notes]") || !out.contains(el)) return;
    const slot = el.querySelector(".wordNotes");
    if (slot.dataset.ready) return;
    slot.textContent = "Loading entry details…";
    try {
      slot.innerHTML = noteContent(await loadNotes(Number(el.dataset.notes)));
      slot.dataset.ready = "1";
    } catch {
      slot.textContent =
        "Could not load this entry. Close and reopen to retry.";
    }
  },
  true,
);
function notesFor(e) {
  return e.notes === undefined
    ? ""
    : '<details class="notes" data-notes="' +
        e.notes +
        '"><summary>Word details <span>Pronunciation, origins &amp; related words</span></summary><div class="wordNotes"></div></details>';
}
// A preview is selected once per entry. Keep spelling evidence distinct from a sense citation.
function exampleScore({ x, e: owner, wiki }, e) {
  const [text, en, , , labels] = x;
  const size = text.trim().split(/\s+/u).length;
  if (
    size < 2 ||
    size > 25 ||
    text.length > 180 ||
    /https?:|\[|\]|\p{Cc}/u.test(text) ||
    /vulgar|obscene|offensive|derogatory|slur|sexual|violence|\b(fuck\w*|shit\w*|bitch|rape|murder\w*|kill\w*|suicide|sex|porn|naked|idiot|bloody)\b|قتل|گالی|جنسی|بلاتکار|हत्या|बलात्कार|गाली/i.test(
      [text, en, ...labels].join(" "),
    )
  )
    return Infinity;
  return (
    (owner === e ? 0 : 18) +
    (en ? 0 : 10) +
    (wiki ? 8 : 0) +
    Math.abs(6 - size) +
    (/[.!?؟۔॥।]$/u.test(text.trim()) ? 0 : 4) +
    labels.length * 2
  );
}
function selectExample(e, records) {
  let best,
    score = Infinity;
  for (const row of records) {
    const value = exampleScore(row, e);
    if (value < score) {
      score = value;
      best = row;
    }
  }
  return best;
}
function excerpt(e, row) {
  const [text, en, r] = row.x;
  return (
    '<div class="sample"><p dir="auto" lang="' +
    e.l +
    '">' +
    marked(text, spans(text, row.variant || e.n, norm), readable) +
    "</p>" +
    (r && settings.romanization ? "<em>" + esc(r) + "</em>" : "") +
    (en ? translation(en) : "") +
    '</div><div class="meta">' +
    exampleCredit(row) +
    "</div>"
  );
}
function entryExample(e, senseNumbers, inline) {
  if (!enabled(e) || !["Reader", "Hindi"].includes(e.k)) return "";
  const index = activeCorpus().index;
  const records = [...(index.get(e.n) || [])];
  if (e.n.includes("़") && !records.length) {
    const plain = e.n.replaceAll("़", "");
    for (const item of index.get(plain) || [])
      records.push({ ...item, variant: plain });
  }
  const own = settings.examples
    ? e.s.flatMap((sense) => sense.x.map((x) => ({ e, sense, x })))
    : [];
  // A spelling hit can belong to a completely different entry (आम).
  const ambiguous = [...(keys.get(e.n) || [])].some(
    (t) => t !== e && t.n === e.n && t.k === e.k,
  );
  const row =
    selectExample(e, own) || (!ambiguous && selectExample(e, records));
  const button =
    '<button class="seeAll" data-sentence="' +
    esc(e.w) +
    '">More examples →</button>';
  if (row) {
    const ownSense = row.e === e ? senseNumbers.get(row.sense) : 0;
    const caption =
      ownSense && e.s.length > 1
        ? "Example · sense " + ownSense
        : ownSense
          ? "Example"
          : row.variant
            ? "Without nukta · check meaning"
            : "In context · spelling match";
    const preview =
      '<section class="spot"><div class="spotTitle"><span>' +
      caption +
      "</span>" +
      button +
      "</div>" +
      (ownSense ? sample(e, row.x) : excerpt(e, row)) +
      "</section>";
    if (ownSense) {
      inline.set(ownSense, preview);
      return "";
    }
    return preview;
  }
  if (ambiguous)
    return (
      '<div class="spot"><button class="seeAll" data-sentence="' +
      esc(e.w) +
      '">Examples across meanings →</button></div>'
    );
  return emptyExample(e);
}
function emptyExample(e) {
  if (db.profile !== "local" || (settings.parallel && settings.wiki)) return "";
  return (
    '<div class="spot"><button class="seeAll" data-check="' +
    esc(e.w) +
    '">Check optional examples for this word →</button></div>'
  );
}
out.addEventListener("click", async (ev) => {
  const b = ev.target.closest("[data-check], [data-companion]");
  if (!b) return;
  const w = b.dataset.check || b.dataset.companion,
    e = [...(keys.get(norm(w)) || [])]
      .filter(enabled)
      .find((r) => r.n === norm(w) && ["Reader", "Hindi"].includes(r.k));
  if (!e) return;
  b.disabled = true;
  b.textContent = "Looking for examples…";
  const records = [];
  for (const type of ["parallel", "wiki"]) {
    if (settings[type] || !(await examplesReady(type))) continue;
    for (const source of db[type]) {
      if (source[0] !== e.l) continue;
      const folded = norm(source[2]),
        plain = e.n.replaceAll("़", "");
      const exact = folded.includes(e.n) && spans(source[2], e.n, norm).length;
      if (
        !exact &&
        (plain === e.n ||
          !folded.includes(plain) ||
          !spans(source[2], plain, norm).length)
      )
        continue;
      records.push({
        variant: exact ? null : plain,
        [type === "parallel" ? "p" : "wiki"]: source,
        x: [source[2], source[5] || "", "", [], []],
      });
    }
  }
  const best = selectExample(e, records);
  if (!b.isConnected) return;
  b.parentElement.innerHTML =
    (best
      ? (best.variant
          ? "<small>One-time preview · without nukta · check meaning</small>"
          : "<small>One-time preview · spelling match</small>") +
        excerpt(e, best)
      : "<small>No suitable preview found.</small>") +
    "<button data-settings>Choose sources →</button>";
});
function inlineSenses(e) {
  const grouped = new Map(),
    senseNumbers = new Map();
  for (const s of e.s) {
    const key = JSON.stringify([s.q, s.g, s.m, s.b]);
    if (!grouped.has(key))
      grouped.set(key, { s, credits: new Set(), num: grouped.size + 1 });
    senseNumbers.set(s, grouped.get(key).num);
    grouped.get(key).credits.add(credit(e, s));
  }
  const rows = [...grouped.values()];
  const inline = new Map();
  const context = entryExample(e, senseNumbers, inline);
  const sharedLabels = commonLabels(e);
  const labels = (s) => {
    const local = s.q.filter((q) => !sharedLabels.includes(q));
    return local.length ? "<small>" + esc(local.join(", ")) + "</small> " : "";
  };
  const common =
    rows.every(
      (row) => row.credits.size === 1 && row.credits.has(credit(e, rows[0].s)),
    ) && ["Reader", "Hindi"].includes(e.k);
  return (
    rows
      .map(
        ({ s, credits }, i) =>
          '<section class="sense"><div class="num">' +
          (i + 1) +
          '</div><div><p class="meaning">' +
          labels(s) +
          esc(s.g) +
          "</p>" +
          (common ? "" : [...credits].join("")) +
          (inline.get(i + 1) || "") +
          "</div></section>",
      )
      .join("") +
    (common ? '<div class="shared">' + credit(e, rows[0].s) + "</div>" : "") +
    context
  );
}
// Keep only opted-in dictionary history. Never store typed suggestions or sentences.
let recent = [];
function recordLookup() {
  if (!settings.history || mode !== "word" || !query || query.length > 90)
    return;
  recent = [
    [query, direction.value],
    ...recent.filter(
      ([value, d]) => norm(value) !== norm(query) || d !== direction.value,
    ),
  ].slice(0, 10);
  remember();
}
function historyList() {
  if (!settings.history || !recent.length) return "";
  return (
    '<section class="recent"><div><h3>Recent searches</h3><button data-forget>Clear history</button></div><div class="family">' +
    recent
      .map(
        ([word, d]) =>
          '<a href="' +
          esc(destination("word", word, d)) +
          '">' +
          tag(word, scriptOf(word)) +
          (d
            ? "<small>" + esc(d.toUpperCase().replace("-", " → ")) + "</small>"
            : "") +
          "</a>",
      )
      .join("") +
    "</div></section>"
  );
}
function applyTypeface() {
  document.documentElement.classList.toggle("naskh", !!settings.naskh);
}
function setSearchScript() {
  q.lang = /[ऀ-ॿ]/u.test(q.value)
    ? "hi"
    : nativeScript.test(q.value)
      ? "ur"
      : "en";
}
function scriptSettings() {
  return (
    '<div class="scriptPrefs"><label><input type="checkbox" data-set="naskh" ' +
    (settings.naskh ? "checked" : "") +
    '>Use Naskh for Urdu</label><bdi lang="ur">کتاب اور پھول</bdi></div>'
  );
}
document.addEventListener("keydown", (e) => {
  if (
    e.key !== "/" ||
    e.ctrlKey ||
    e.altKey ||
    e.metaKey ||
    e.isComposing ||
    e.target.closest("input,select,textarea,[contenteditable]") ||
    document.querySelector("dialog[open]")
  )
    return;
  e.preventDefault();
  q.focus();
  q.select();
});
// Only suggest enabled headwords within one edit. A near match is never a definition.
function oneEdit(a, b) {
  if (Math.abs(a.length - b.length) > 1 || a === b) return false;
  let i = 0;
  while (i < a.length && a[i] === b[i]) i++;
  if (a.length === b.length)
    return (
      a.slice(i + 1) === b.slice(i + 1) ||
      (a[i] === b[i + 1] &&
        b[i] === a[i + 1] &&
        a.slice(i + 2) === b.slice(i + 2))
    );
  return a.length > b.length
    ? a.slice(i + 1) === b.slice(i)
    : a.slice(i) === b.slice(i + 1);
}
function nearby(t) {
  const n = norm(t);
  if (!nativeScript.test(n) || n.length < 3 || n.length > 32) return [];
  return unique(
    entries.filter(
      (e) =>
        eligible(e) && ["Reader", "Hindi"].includes(e.k) && oneEdit(n, e.n),
    ),
  )
    .sort((a, b) => frequencyOrder(a.w, b.w))
    .slice(0, 5);
}
function searchSort(a, b) {
  const n = norm(q.value);
  return (
    Number(b.n === n) - Number(a.n === n) ||
    frequencyOrder(a.w, b.w) ||
    a.n.length - b.n.length
  );
}

// Cross-script examples remain in the source language and require an overlapping gloss.
function linkedExamples(e) {
  if (!enabled(e) || !["Reader", "Hindi"].includes(e.k)) return "";
  const targets = linkedTargets(e).filter(({ shared }) => shared.length);
  if (!targets.length) return "";
  const rows = settings.examples
    ? targets.flatMap(({ t, shared }) =>
        shared.flatMap((sense) => sense.x.map((x) => ({ e: t, sense, x }))),
      )
    : [];
  const row = selectExample(e, rows);
  const t = row?.e || targets[0].t;
  const l = L[t.l];
  const options =
    db.profile === "local" && (!settings.parallel || !settings.wiki);
  if (
    !row &&
    !options &&
    !settings.examples &&
    !settings.wiki &&
    !settings.parallel
  )
    return "";
  return (
    '<section class="card companion"><h3>' +
    l +
    " usage</h3>" +
    '<button class="linkedWord" data-word="' +
    esc(t.w) +
    '">' +
    tag(t.w, t.l) +
    " ↗</button>" +
    (row
      ? "<small>" +
        esc(row.sense.g) +
        "</small>" +
        sample(t, row.x) +
        credit(t, row.sense)
      : "<small>Linked spelling · meanings can differ</small>") +
    (!row && options
      ? '<div class="spot"><button data-companion="' +
        esc(t.w) +
        '" class="seeAll">Preview optional ' +
        l +
        " example →</button></div>"
      : "") +
    '<button class="seeAll" data-other-examples="' +
    esc(t.w) +
    '">Search ' +
    l +
    " sentences →</button></section>"
  );
}
out.addEventListener("click", (ev) => {
  const target = ev.target.closest("[data-other-examples]")?.dataset
    .otherExamples;
  if (!target) return;
  setDirection(scriptOf(target) + "-en");
  go("sent", target);
});

// Navigation-only localization pilot. Keep language selection independent of the entry.
function localePicker() {
  return (
    '<label>Navigation preview <select id="locale">' +
    Object.entries({ en: "English", ur: "اردو", hi: "हिन्दी" })
      .map(
        ([l, name]) =>
          '<option value="' +
          l +
          '" ' +
          ((settings.locale || "en") === l ? "selected" : "") +
          ">" +
          name +
          "</option>",
      )
      .join("") +
    "</select></label>"
  );
}
function localizeControls() {
  const l = ["hi", "ur"].includes(settings.locale) ? settings.locale : "en";
  const words = {
    en: ["Dictionary", "Sentences", "Saved", "Sources", "Search"],
    ur: ["لغت", "جملے", "محفوظ", "ماخذ", "تلاش"],
    hi: ["शब्दकोश", "वाक्य", "सहेजे गए", "स्रोत", "खोजें"],
  }[l];
  const bar = document.querySelector(".bar");
  bar.dir = l === "ur" ? "rtl" : "ltr";
  ["word", "sent", "saved", "sources", "go"].forEach((id, i) => {
    const b = $(id);
    b.setAttribute("aria-label", words[i]);
    if (id === "go") return;
    const el = b.querySelector("span") || b;
    el.lang = l;
    el.textContent = words[i];
  });
  if (l !== "en")
    q.placeholder =
      l === "ur"
        ? mode === "sent"
          ? "جملے تلاش کریں"
          : "لفظ تلاش کریں"
        : mode === "sent"
          ? "वाक्य खोजें"
          : "शब्द खोजें";
}
