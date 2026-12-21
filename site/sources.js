// Keep auxiliary evidence out of the gloss index, related words and autocomplete.
const shelf = {
  Reader: ["Urdu Reader", "ur"],
  Hindi: ["Hindi Reader", "hi"],
  tables: ["English Wiktionary tables"],
  Terminology: ["Unicode terminology", "ur"],
  Extended: ["Hindustani Extended · generated spellings"],
  Selected: ["Selected Urdu Wiktionary links", "ur"],
  Editorial: ["Urdu Editorial · AI-assisted definitions", "ur"],
  englishUr: ["English entries · Urdu Wiktionary", "ur", "ur"],
  englishPhrases: ["Urdu phrase links · Wiktionary", "ur", "ur"],
  englishHi: ["English entries · Hindi Wiktionary", "hi", "hi"],
  monoUr: ["Urdu in Urdu · Wiktionary", "ur", "ur"],
  monoHi: ["Hindi in Hindi · Wiktionary", "hi", "hi"],
  ar: ["Urdu in Arabic · Wiktionary", "ur", "ar"],
  fa: ["Urdu in Persian · Wiktionary", "ur", "fa"],
  german: ["Urdu in German · Wiktionary", "ur", "de"],
  french: ["Hindi in French · Wiktionary", "hi", "fr"],
  platts: ["Platts · 1884 · scan drafts"],
  sagar: ["Hindi Shabdsagar · historical selection", "hi", "hi"],
};
const sourceKey = (e) => (e.k.startsWith("Extended") ? "Extended" : e.k);
const supplement = new Map();
let reveals = [];
function prepareShelf() {
  const available = Object.keys(shelf).filter((k) =>
    k === "Editorial" || k === "Selected"
      ? db.profile === "local"
      : (!shelf[k][2] && k !== "platts") || Object.hasOwn(db.extra, k),
  );
  settings.order = [...new Set([...settings.order, ...available])].filter((k) =>
    available.includes(k),
  );
  for (const [k, rows] of Object.entries(db.extra)) {
    for (const row of rows) {
      const item = { k, row };
      add(supplement, norm(row[0]), item);
      if (k === "platts" || k.startsWith("english"))
        add(supplement, norm(row[1]), item);
    }
  }
}
function state(k) {
  return settings.hidden.includes(k) ? "hide" : settings[k] ? "show" : "peek";
}
function sourcePanel() {
  return (
    "<h3 id=dictionaries>Dictionaries</h3><p>Show includes results automatically. Preview offers a one-time reveal for matching entries. Hide removes even that hint. Arrows set the order of native results and previews. English keeps direct tables before matching and related definitions.</p>" +
    settings.order
      .map((k, i) => {
        const title = shelf[k][0];
        return (
          '<div class="pref"><span>' +
          esc(title) +
          '</span><select data-visibility="' +
          k +
          '" aria-label="' +
          esc(title) +
          '">' +
          Object.entries({ show: "Show", peek: "Preview", hide: "Hide" })
            .map(
              ([v, label]) =>
                '<option value="' +
                v +
                '" ' +
                (state(k) === v ? "selected" : "") +
                ">" +
                label +
                "</option>",
            )
            .join("") +
          "</select>" +
          [-1, 1]
            .map(
              (d) =>
                '<button type="button" data-move="' +
                k +
                '" data-delta="' +
                d +
                '" aria-label="Move ' +
                esc(title) +
                (d === 1 ? " down" : " up") +
                '" ' +
                (!settings.order[i + d] ? "disabled" : "") +
                ">" +
                (d === 1 ? "↓" : "↑") +
                "</button>",
            )
            .join("") +
          "</div>"
        );
      })
      .join("") +
    "<h3 id=example-options>Examples</h3>"
  );
}
function changeShelf(el) {
  const k = el.dataset.visibility;
  settings.hidden = settings.hidden.filter((x) => x !== k);
  if (el.value === "hide") settings.hidden.push(k);
  settings[k] = el.value === "show";
  remember();
  render();
}
function moveSource(b) {
  const k = b.dataset.move,
    i = settings.order.indexOf(k),
    j = i + Number(b.dataset.delta);
  if (i < 0 || !settings.order[j]) return;
  [settings.order[i], settings.order[j]] = [
    settings.order[j],
    settings.order[i],
  ];
  remember();
  render();
  panel();
  $("inside")
    .querySelector('select[data-visibility="' + k + '"]')
    .focus();
}
function extraCard(k, items, native) {
  const [title, l, edition] = shelf[k];
  const links = k.startsWith("english");
  const note =
    k === "englishPhrases"
      ? "English verb entries listing these complete Urdu phrases. Each link may represent only one sense. Most links have not been individually reviewed."
      : k === "platts"
        ? "AI-assisted headword drafts from the 1884 edition. Check each scan for recognition errors and historical usage."
        : links
          ? native
            ? "Backlinks to English entries listing this spelling. Grammatical labels describe the English word."
            : "Linked labels from English entries. Grammar refers to English. Sense distinctions may be incomplete."
          : "Extracted from Wiktionary contributors · unreviewed" +
            (k === "sagar" ? " · historical text, selected spellings" : "");
  return (
    '<section class="card evidence"><h3>' +
    esc(title) +
    '</h3><p class="note">' +
    note +
    "</p>" +
    items
      .slice(0, limit)
      .map(({ row }) => {
        if (k === "platts") {
          const [u, h, g, part, page, id, img, excerpt] = row;
          return (
            '<div class="backlink">' +
            tag(u, "ur") +
            " " +
            tag(h, "hi") +
            "<p>" +
            url(
              "https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884",
              "Platts · part " + part + " · PDF page " + page + " · " + id,
            ) +
            ' · <a target="_blank" rel="noopener" href="Platts-finder.html#v=' +
            encodeURIComponent(part) +
            "&amp;p=" +
            encodeURIComponent(page) +
            '">Full page ↗</a></p><img loading="lazy" alt="Scan of entry ' +
            esc(id) +
            '" src="' +
            (online ? "/data/" : "data:image/png;base64,") +
            img +
            '"><p>' +
            (h || excerpt
              ? "AI-assisted excerpt · awaiting independent review"
              : "Raw OCR · may include neighboring entries") +
            "</p><bdi>" +
            esc(excerpt || g) +
            "</bdi>" +
            (excerpt && g
              ? "<details><summary>Compare raw OCR</summary><bdi>" +
                esc(g) +
                "</bdi></details>"
              : "") +
            "</div>"
          );
        }
        const [a, b, c, rev] = row;
        const article = links ? a : c;
        const link =
          "https://" +
          edition +
          ".wiktionary.org/" +
          (rev
            ? "w/index.php?oldid=" + encodeURIComponent(rev)
            : "wiki/" + encodeURIComponent(article));
        return (
          '<div class="backlink">' +
          (links
            ? jump(native ? a : b, native ? "en" : l, c)
            : tag(c, l) +
              '<p dir="auto" lang="' +
              edition +
              '">' +
              esc(b) +
              "</p>") +
          (links && row[4]
            ? '<p class="note">AI review · ' + esc(row[4]) + "</p>"
            : "") +
          url(
            link,
            edition +
              " Wiktionary · " +
              article +
              (rev ? " · revision " + rev : " · via Kaikki"),
          ) +
          "</div>"
        );
      })
      .join("") +
    more(items.length) +
    "</section>"
  );
}
function dictionary() {
  const n = norm(lookup),
    native = nativeScript.test(n);
  const visible = [],
    optional = [];
  reveals = [];
  const rows = [...(supplement.get(n) || [])].filter(
    ({ k }) =>
      !lang.value ||
      (k === "platts" ? (/[ऀ-ॿ]/.test(n) ? "hi" : "ur") : shelf[k][1]) ===
        lang.value,
  );
  const matches = [...(keys.get(n) || [])]
    .filter((e) => !lang.value || lang.value === e.l)
    .sort(
      (a, b) =>
        Number(b === preferredEntry) - Number(a === preferredEntry) ||
        Number(b.n === n) - Number(a.n === n),
    );
  const hits = native ? [] : reverseHits(n, true);
  if (!native)
    visible.push(
      renderEnglish(
        tableRows(tables, n),
        hits.filter((x) => enabled(x.e)),
        rows.some(({ k }) => state(k) === "show"),
      ),
    );
  let first = true;
  for (const k of settings.order) {
    if (state(k) === "hide") continue;
    let draw;
    const extra = rows.filter((x) => x.k === k);
    if (extra.length) draw = () => extraCard(k, extra, native);
    else if (k === "tables") {
      if (native) {
        const html = sourceMatches(true);
        if (html)
          draw = () =>
            state("tables") === "show" && find(lookup).length
              ? '<details class="card moreTables"><summary>English translation tables · ' +
                tableRows(byTarget, n).length +
                " linked senses</summary>" +
                html +
                "</details>"
              : html;
      } else if (!settings.tables) {
        const a = tableRows(tables, n, true);
        if (a.length) draw = () => renderEnglish(a, []);
      }
    } else if (native) {
      const a = matches.filter((e) => sourceKey(e) === k);
      if (a.length) draw = () => readerResults(a, state(k) === "show" && first);
    } else if (!settings[k]) {
      const a = hits.filter((x) => sourceKey(x.e) === k && x.score < 3);
      if (a.length) draw = () => renderEnglish([], a);
    }
    if (!draw) continue;
    if (state(k) === "show") {
      visible.push(draw());
      if (matches.some((e) => sourceKey(e) === k)) first = false;
    } else {
      const id = reveals.push(draw) - 1;
      optional.push(
        '<details data-peek="' +
          k +
          '"><summary>' +
          esc(shelf[k][0]) +
          '</summary><div data-draw="' +
          id +
          '"></div></details>',
      );
    }
  }
  if (!visible.length) visible.push(spellingSuggestions(n) || readerResults());
  return (
    visible.join("") +
    (optional.length
      ? '<section class="card previews"><h3>Also found in</h3><small>Open for this search only</small>' +
        optional.join("") +
        "</section>"
      : "")
  );
}
out.addEventListener(
  "toggle",
  (ev) => {
    const el = ev.target;
    if (!el.open || !el.dataset.peek || !out.contains(el)) return;
    const slot = el.querySelector("[data-draw]");
    if (!slot.hasChildNodes())
      slot.innerHTML = reveals[Number(slot.dataset.draw)]();
  },
  true,
);
