"""Reproducible screening of Urdu-edition evidence. No automatic promotions."""
from pathlib import Path
import csv, json, hashlib
from collections import defaultdict, Counter
from english import translations
from coverage13 import inventory, wikirows
from editions import ROOT

DEST = Path("reports/m15")


def sample():
    direct = {(r[0].lower(), r[4]) for r in translations("web") if r[3] == "ur"}
    heads, forms, t = inventory("ur")
    known = heads | forms | t
    freq = {w: c for w, c, d, r in wikirows("ur") if d >= 5}
    allrows = []
    for kind, name, size in [
        ("label", "englishUr", 48),
        ("phrase", "englishPhrases", 24),
    ]:
        a = json.loads((ROOT / (name + ".json")).read_text())
        rows = defaultdict(list)
        for en, w, pos, rev in a:
            if (en.lower(), w) not in direct:
                rows[en.lower(), w].append([en, w, pos, rev])

        def shuffle(x):
            return hashlib.sha256(("lafz-15|" + repr(x)).encode()).digest()

        order = sorted(rows, key=shuffle)
        allrows.extend([kind, *rows[k][0]] for k in order[:size])
        if kind == "label":
            top = sorted(
                {w for _, w in order if w not in known},
                key=lambda w: (-freq.get(w, 0), w),
            )[:20]
            for w in top:
                k = next(k for k in order if k[1] == w)
                allrows.append(["frequent", *rows[k][0]])
    return allrows


def key(row):
    return hashlib.sha256("\t".join(row).encode()).hexdigest()[:24]


def decisions():
    with Path("lexicon/screen15.tsv").open() as f:
        return {r["fingerprint"]: r for r in csv.DictReader(f, delimiter="\t")}


def screened(rows):
    rules = decisions()
    return [r for r in rows if rules.get(key(r), {}).get("decision") != "hold"]


def build():
    DEST.mkdir(exist_ok=True, parents=True)
    rules = decisions()
    chosen = sample()
    assert len(chosen) == len(rules) and {key(r[1:]) for r in chosen} == rules.keys()
    counts = Counter()
    with (DEST / "audit.tsv").open("w") as out:
        wr = csv.writer(out, delimiter="\t")
        wr.writerow(
            [
                "group",
                "English",
                "Urdu",
                "source POS",
                "source revision",
                "AI screening",
                "reason",
            ]
        )
        for group, *row in chosen:
            rule = rules[key(row)]
            assert rule["group"] == group
            counts[group, rule["decision"]] += 1
            wr.writerow(
                [
                    group,
                    *row[:-1],
                    "https://ur.wiktionary.org/w/index.php?oldid=" + row[-1],
                    rule["decision"],
                    rule["note"],
                ]
            )
    print(counts)
    from compounds14 import export

    candidates = screened(json.loads((ROOT / "englishPhrases.json").read_text()))
    print(len(candidates), len(set(r[1] for r in candidates)))
    export(candidates, "2")


if __name__ == "__main__":
    build()
