"""Local clickable probe and phrase evidence browser. No website ingestion."""
import csv, json
from pathlib import Path
from editions import ROOT
from reader14 import aliases


def read(path):
    with path.open() as f:
        return list(csv.reader(f, delimiter="\t"))[1:]


def build():
    probes = read(Path("docs/lookup-probes.tsv"))
    keys = {l: {w for w, *_ in aliases(l)} for l in ["hi", "ur"]}
    for r in probes:
        r.append("alias" if r[0] != "en" and r[3] in keys[r[1]] else r[4])
    linked = {r[1] for r in json.loads((ROOT / "englishPhrases.json").read_text())}
    phrases = []
    for l in ["ur", "hi"]:
        rows = read(ROOT / (l + "-phrases.tsv"))
        for w, n, forms, pack, sample, tid, occ, docs in rows:
            if w in linked and pack == "unresolved":
                pack = "phrase link"
            phrases.append(
                [l, w, int(n), int(forms), pack, sample, tid, int(occ), int(docs)]
            )
        print(
            l,
            "matched by new phrase pack",
            sum(x[0] == l and x[4] == "phrase link" for x in phrases),
        )
    data = json.dumps([probes, phrases], ensure_ascii=False).replace("<", r"\u003c")
    html = Path("site/fieldnotes.html").read_text().replace("DATA_HERE", data)
    Path("artifacts/community/Fieldnotes.html").write_text(html)


if __name__ == "__main__":
    build()
