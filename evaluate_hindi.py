"""Exercise Hindi in Yomitan against local HDTB and a dictionary with links withheld."""
from hindi import REPORT, ZIP, normalize, TERM
from build import source
from compare import rank
from integration import run_test
import json, tempfile, zipfile
from pathlib import Path


def evaluate():
    categories = {
        "NOUN": "noun",
        "VERB": "verb",
        "ADJ": "adj",
        "ADV": "adv",
        "ADP": "postp",
        "PRON": "pron",
    }
    targets = {}
    for line in source("hi_hdtb", "hi-dev.conllu").open():
        f = line.split("\t")
        if (
            len(f) != 10
            or f[3] not in categories
            or not all(TERM.fullmatch(w) for w in f[1:3])
        ):
            continue
        c = dict(surface=f[1], lemma=normalize(f[2]), pos=categories[f[3]])
        targets[tuple(c.values())] = c
    queries = list(dict.fromkeys(c["surface"] for c in targets.values()))
    (REPORT / "queries.json").write_text(json.dumps(queries, ensure_ascii=False))
    with tempfile.TemporaryDirectory(dir=REPORT) as folder:
        minimal = Path(folder) / "without-links.zip"
        with zipfile.ZipFile(ZIP) as old, zipfile.ZipFile(minimal, "w") as new:
            for name in old.namelist():
                data = json.loads(old.read(name))
                if name.startswith("term_bank_"):
                    data = [r for r in data if r[2] != "non-lemma"]
                    if not data:
                        continue
                new.writestr(name, json.dumps(data, ensure_ascii=False))
        run_test("lookup-hi.mjs", [("Hindi", ZIP), ("WithoutLinks", minimal)])
    results = {}
    for mode in ("any", "normalized", "native"):
        rows = json.loads((REPORT / (mode + ".json")).read_text())
        out = dict(zip(queries, rows, strict=True))
        results[mode] = [rank(c, out[c["surface"]]) for c in targets.values()]
    for inflected in (False, True):
        keep = [
            i
            for i, c in enumerate(targets.values())
            if not inflected or normalize(c["surface"]) != c["lemma"]
        ]
        for mode, r in results.items():
            print(
                "inflected" if inflected else "all",
                mode,
                len(keep),
                "recovered",
                sum(bool(r[i]) for i in keep),
                "first",
                sum(r[i] == 1 for i in keep),
            )
    report = [
        dict(c, **{mode: r[i] for mode, r in results.items()})
        for i, c in enumerate(targets.values())
    ]
    (REPORT / "development.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2)
    )
    print(
        "lost",
        sum(bool(c["normalized"]) and not c["native"] for c in report),
        "demoted",
        sum(c["normalized"] == 1 and c["native"] != 1 for c in report),
    )


if __name__ == "__main__":
    evaluate()
