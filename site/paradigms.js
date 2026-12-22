function paradigm(e) {
  if (!e.grid) return "";
  const counts = activeCorpus().index;
  const searched = norm(lookup);
  const highlight = e.p !== "noun" || searched !== norm(e.w);
  const cells = new Set(
    e.grid.flatMap(([, , , rows]) =>
      rows.flatMap(([, a, b]) => [norm(a), norm(b)]),
    ),
  );
  const attested = [...cells].filter((w) => counts.has(w)).length;
  function cell(w) {
    const count = counts.get(norm(w))?.size || 0;
    return (
      "<td" +
      (highlight && searched === norm(w) ? ' class="current"' : "") +
      ">" +
      tag(w, e.l) +
      (count
        ? '<button data-sentence="' +
          esc('"' + w + '"') +
          '" aria-label="' +
          esc(w) +
          " · " +
          count +
          ' exact examples">' +
          count +
          (count === 1 ? " example" : " examples") +
          " →</button>"
        : "<small>No examples</small>") +
      "</td>"
    );
  }
  const credit = e.s.find((s) => s.t === e.l && s.u);
  return (
    '<details class="paradigm"><summary>' +
    (e.p === "verb" ? "Conjugation" : "Declension") +
    " · " +
    tag(e.w, e.l) +
    '<span class="formCounts">' +
    attested +
    " of " +
    cells.size +
    " spellings in examples</span></summary>" +
    '<p class="note">Selected rows from ' +
    (credit ? url(credit.u, "English Wiktionary") : "English Wiktionary") +
    " via Kaikki. Forms are normalized for search. Example counts use enabled sources and match the spelling. The sense or grammatical role can differ.</p>" +
    ((db.wiki.length || packs?.wiki) && !settings.wiki
      ? '<button class="wiki-toggle" data-wiki>Include Wikipedia examples</button>'
      : "") +
    e.grid
      .map(
        ([name, a, b, rows]) =>
          "<table><caption>" +
          esc(name) +
          '</caption><thead><tr><th scope="col">' +
          (name === "Declension"
            ? "Case"
            : name === "Past habitual"
              ? "Number"
              : ["Simple future", "Present habitual"].includes(name)
                ? "Subject"
                : "Form") +
          '</th><th scope="col">' +
          esc(a) +
          '</th><th scope="col">' +
          esc(b) +
          "</th></tr></thead><tbody>" +
          rows
            .map(
              ([label, x, y]) =>
                '<tr><th scope="row">' +
                (nativeScript.test(label) ? tag(label, e.l) : esc(label)) +
                "</th>" +
                cell(x) +
                cell(y) +
                "</tr>",
            )
            .join("") +
          "</tbody></table>",
      )
      .join("") +
    "</details>"
  );
}
