"""Local evidence only. Keep source fields separate from modern definitions."""
import base64, csv, json, re
from pathlib import Path
from editions import ROOT
from coverage13 import wikirows
from english import normalize


def previews():
    data = {}
    for key in [
        "englishUr",
        "englishHi",
        "monoUr",
        "monoHi",
        "ar",
        "fa",
        "german",
        "french",
        "sagar",
    ]:
        p = ROOT / (key + ".json")
        if not p.exists():
            continue
        rows = json.loads(p.read_text())
        if key == "sagar":
            frequent = {w for w, _, d, r in wikirows("hi") if d >= 5 and r <= 100000}
            rows = [r for r in rows if r[0] in frequent]
        data[key] = rows
    drafts = []
    path = Path("reports/m13/platts.tsv")
    if path.exists():
        for row in csv.DictReader(path.open(), delimiter="\t"):
            img = path.with_name("entry-" + row["id"] + ".png")
            drafts.append(
                [
                    row["draft"],
                    "",
                    row["excerpt"],
                    row["part"],
                    row["page"],
                    row["id"],
                    base64.b64encode(img.read_bytes()).decode(),
                ]
            )
    pilot = Path("artifacts/Platts.html")
    if pilot.exists() and Path("raw/platts-pilot.tsv").exists():
        crops = dict(
            re.findall(
                r'<article id="(\w+)"><img [^>]*?base64,([A-Za-z0-9+/=]+)"',
                pilot.read_text(),
            )
        )
        for row in csv.DictReader(Path("raw/platts-pilot.tsv").open(), delimiter="\t"):
            drafts.append(
                [
                    row["urdu"],
                    row["hindi"],
                    row["excerpt"],
                    "1",
                    "21",
                    row["id"],
                    crops[row["id"]],
                ]
            )
    if drafts:
        data["platts"] = drafts
    return data


if __name__ == "__main__":
    print({k: len(a) for k, a in previews().items()})
