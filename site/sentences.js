// The article's emphasis belongs on the entry page. In search, generate
// ranges from the actual displayed strings, before escaping or adding links.
let matchMode = "forms";
const nativeScript = /[\u0600-\u06ff\u0900-\u097f]/u;
function spans(text, needle, fold, partial = false) {
  if (!needle || !text) return [];
  const ranges = [];
  const tokens = [...text.matchAll(/[\p{L}\p{M}\p{N}\u200c\u200d]+/gu)];
  if (partial) {
    // Keep the original graphemes intact even when the search folds marks.
    let folded = "",
      positions = [];
    for (const m of text.matchAll(/(\P{M}\p{M}*|\p{M}+)/gu)) {
      const part = /\s/u.test(m[0]) ? " " : fold(m[0]);
      folded += part;
      for (let i = 0; i < part.length; i++)
        positions.push([m.index, m.index + m[0].length]);
    }
    for (
      let i = folded.indexOf(needle);
      i >= 0;
      i = folded.indexOf(needle, i + needle.length)
    )
      ranges.push([positions[i][0], positions[i + needle.length - 1][1]]);
    return ranges;
  }
  const count = needle.match(/[\p{L}\p{M}\p{N}]+/gu)?.length || 0;
  if (!count) return [];
  for (let i = 0; i + count <= tokens.length; i++) {
    const start = tokens[i].index,
      last = tokens[i + count - 1],
      end = last.index + last[0].length;
    if (fold(text.slice(start, end)) === needle) {
      ranges.push([start, end]);
      i += count - 1;
    }
  }
  return ranges;
}
function marked(text, ranges, format = esc) {
  let html = "",
    i = 0;
  for (const [a, b] of ranges) {
    html +=
      format(text.slice(i, a)) +
      "<mark>" +
      format(text.slice(a, b)) +
      "</mark>";
    i = b;
  }
  return html + format(text.slice(i));
}
function sentences() {
  const quoted = /^["“].+["”]$/u.test(query);
  const kind = quoted ? "exact" : matchMode;
  const n = norm(quoted ? query.slice(1, -1) : lookup);
  const native = nativeScript.test(n);
  const dotted =
    kind === "forms" && n.includes("़") ? n.replaceAll("़", "") : "";
  const inflected = new Set(),
    readings = new Set();
  if (native && n && kind === "forms") {
    for (const e of find(n)) {
      if (e.n !== n) continue;
      if (e.roman) readings.add(e.roman);
      for (const [surface] of e.f) inflected.add(norm(surface));
    }
  }
  const res = [];
  function consider({ e, sense, x, p, wiki }) {
    const [text, en, r] = x;
    const partial = kind === "partial";
    const hits = native ? spans(text, n, norm, partial) : [];
    const alternate =
      !!dotted && !hits.length && !!spans(text, dotted, norm).length;
    if (alternate) hits.push(...spans(text, dotted, norm));
    const enHits = nativeScript.test(n) ? [] : spans(en, n, norm, partial);
    const romHits = [];
    const direct = hits.length || enHits.length;
    if (n && !direct && !inflected.size) return;
    if (!hits.length && inflected.size) {
      for (const m of text.matchAll(/[\p{L}\p{M}\u200c\u200d]+/gu)) {
        if (inflected.has(norm(m[0])))
          hits.push([m.index, m.index + m[0].length]);
      }
    }
    if (n && !direct && !hits.length) return;
    if (hits.length && r) {
      for (const m of r.matchAll(/[\p{L}\p{M}]+/gu)) {
        if (readings.has(latin(m[0])))
          romHits.push([m.index, m.index + m[0].length]);
      }
    }
    const own = e && e.n === n;
    const rank = !n
      ? 0
      : own
        ? direct
          ? 0
          : 0.5
        : !direct
          ? 3
          : hits.length
            ? 1
            : 2;
    res.push({
      e,
      sense,
      x,
      p,
      wiki,
      hits,
      enHits,
      romHits,
      alternate,
      rank: rank + (wiki ? 4 : 0),
    });
  }
  const corpus = activeCorpus();
  const indexed =
    native &&
    kind === "exact" &&
    /^[\p{L}\p{M}\p{N}]+(?: [\p{L}\p{M}\p{N}]+)?$/u.test(n);
  for (const record of indexed ? corpus.index.get(n) || [] : corpus.records) {
    if (record.wiki && !native && n) continue;
    consider(record);
  }
  res.sort((a, b) => a.rank - b.rank);
  return (
    '<section class="card"><h2>' +
    res.length.toLocaleString() +
    " examples" +
    (n ? " for " + esc(query) : "") +
    "</h2>" +
    '<div class="search-opts"><select id="match-mode" aria-label="Sentence matching" ' +
    (quoted ? "disabled" : "") +
    ">" +
    Object.entries({
      forms: "Words and forms",
      exact: "Exact word or phrase",
      partial: "Partial text",
    })
      .map(
        ([k, v]) =>
          '<option value="' +
          k +
          '" ' +
          (kind === k ? "selected" : "") +
          ">" +
          v +
          "</option>",
      )
      .join("") +
    "</select><button data-settings>Choose sources →</button></div>" +
    res
      .slice(0, limit)
      .map(
        ({ e, sense, x, p, wiki, hits, enHits, romHits, rank, alternate }) => {
          const [text, en, r, , labels] = x;
          const creditLine = exampleCredit({ e, sense, p, wiki });
          return (
            '<section class="sentence"><div class="sample"><p lang="' +
            (e?.l || wiki?.[0] || p[0]) +
            '" dir="auto">' +
            marked(text, hits, readable) +
            "</p>" +
            (r && settings.romanization
              ? "<em>" + marked(r, romHits) + "</em>"
              : "") +
            (labels.length
              ? "<small>" + esc(labels.join(", ")) + "</small> "
              : "") +
            (wiki
              ? ""
              : settings.translations
                ? marked(en, enHits)
                : "<details><summary>Show translation</summary>" +
                  marked(en, enHits) +
                  "</details>") +
            '</div><div class="meta">' +
            (alternate
              ? '<span class="tag">Spelling without nukta · check meaning</span>'
              : "") +
            ([0.5, 3].includes(rank)
              ? '<span class="tag">Form match</span>'
              : "") +
            creditLine +
            "</div></section>"
          );
        },
      )
      .join("") +
    more(res.length) +
    "</section>"
  );
}

function exampleCredit({ e, sense, p, wiki }) {
  return wiki
    ? wikiCredit(wiki)
    : p
      ? "Tatoeba · " +
        url(
          "https://tatoeba.org/en/sentences/show/" + p[1],
          p[3] + " #" + p[1],
        ) +
        " " +
        url(
          "https://tatoeba.org/en/sentences/show/" + p[4],
          p[6] + " #" + p[4],
        ) +
        " · CC BY 2.0 FR"
      : 'Example from <button class="token" data-word="' +
        esc(e.w) +
        '">' +
        tag(e.w, e.l) +
        "</button> · " +
        url(sense.u, "Wiktionary");
}
