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
        '"><summary>Word details <span>Pronunciation, origins and related words where available</span></summary><div class="wordNotes"></div></details>';
}
function inlineSenses(e) {
  const credits = e.s.map((s) => credit(e, s));
  const shared =
    ["Reader", "Hindi"].includes(e.k) &&
    credits.length > 1 &&
    credits.every((c) => c === credits[0]);
  return (
    e.s
      .map(
        (s, i) =>
          '<section class="sense"><div class="num">' +
          (i + 1) +
          '</div><div><p class="meaning">' +
          (s.q.length ? "<small>" + esc(s.q.join(", ")) + "</small> " : "") +
          esc(s.g) +
          "</p>" +
          (shared ? "" : credits[i]) +
          (settings.examples && s.x.length
            ? sample(e, s.x[0]) +
              (s.x.length > 1
                ? "<details><summary>More examples (" +
                  (s.x.length - 1) +
                  ")</summary>" +
                  s.x
                    .slice(1)
                    .map((x) => sample(e, x))
                    .join("") +
                  "</details>"
                : "")
            : "") +
          "</div></section>",
      )
      .join("") + (shared ? '<div class="shared">' + credits[0] + "</div>" : "")
  );
}

// Keep only opted-in dictionary history. Never store typed suggestions or sentences.
let recent = [];
function recordLookup() {
  if (!settings.history || mode !== "word" || !query || query.length > 90)
    return;
  recent = [
    query,
    ...recent.filter((value) => norm(value) !== norm(query)),
  ].slice(0, 10);
  remember();
}
function historyList() {
  if (!settings.history || !recent.length) return "";
  return (
    '<section class="recent"><div><h3>Recent searches</h3><button data-forget>Clear history</button></div><div class="family">' +
    recent
      .map(
        (word) =>
          '<button data-word="' +
          esc(word) +
          '">' +
          tag(
            word,
            /[ऀ-ॿ]/u.test(word) ? "hi" : nativeScript.test(word) ? "ur" : "en",
          ) +
          "</button>",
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
