// Count each example once per normalized spelling, using the same boundaries
// as quoted sentence search. Source toggles invalidate the counts.
let formCounts, countsKey;
function exampleCounts() {
  const key = JSON.stringify([
    lang.value,
    settings.examples,
    settings.parallel,
    settings.Reader,
    settings.Hindi,
  ]);
  if (formCounts && key === countsKey) return formCounts;
  countsKey = key;
  formCounts = new Map();
  function count(text) {
    const seen = new Set(),
      tokens = [...text.matchAll(/[\p{L}\p{M}\p{N}\u200c\u200d]+/gu)];
    for (let i = 0; i < tokens.length; i++) {
      const here = tokens[i];
      seen.add(norm(here[0]));
      if (i > 0)
        seen.add(
          norm(text.slice(tokens[i - 1].index, here.index + here[0].length)),
        );
    }
    for (const word of seen)
      formCounts.set(word, (formCounts.get(word) || 0) + 1);
  }
  if (settings.examples)
    for (const { e, x } of samples) if (eligible(e)) count(x[0]);
  if (settings.parallel)
    for (const p of db.parallel)
      if (!lang.value || lang.value === p[0]) count(p[2]);
  return formCounts;
}
function paradigm(e) {
  if (!e.grid) return "";
  const counts = exampleCounts();
  function cell(w) {
    const count = counts.get(norm(w)) || 0;
    return (
      "<td" +
      (norm(query) === norm(w) ? ' class="current"' : "") +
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
    "</summary>" +
    '<p class="note">Selected rows from ' +
    (credit ? url(credit.u, "English Wiktionary") : "English Wiktionary") +
    " via Kaikki. Forms are normalized for search. Example counts use enabled sources and match the spelling. The sense or grammatical role can differ.</p>" +
    e.grid
      .map(
        ([name, a, b, rows]) =>
          "<table><caption>" +
          esc(name) +
          '</caption><thead><tr><th scope="col">' +
          (name === "Declension"
            ? "Case"
            : name === "Present habitual"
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
