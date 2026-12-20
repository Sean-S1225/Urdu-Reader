"""Compare every surviving Urdu-edition backlink to two separate indexes.
Research only. No concept data is used by the web build."""
from pathlib import Path
from collections import defaultdict, Counter
import csv
from audit import rows
from check14 import payload
from frequency import norm

OUT = Path("reports/m16")


def pair(en, ur):
    return " ".join(en.lower().split()), norm("ur", ur)


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    db = payload("Lafz.html")
    direct = {pair(r[0], r[4]) for r in db["tables"] if r[3] == "ur"}
    concepts = defaultdict(set)
    for w, _, pos, _, _, evidence, *_ in rows(
        Path("artifacts/community/Urdu-Concepts-1.zip")
    ):
        for en in evidence[0].split(", "):
            concepts[pair(en, w)].add(pos)
    grammar = {"اسم": "noun", "فعل": "verb", "صفت": "adj", "متعلق فعل": "adv"}
    stats = Counter()
    seen = set()
    with (OUT / "links.tsv").open("w") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow(
            [
                "English",
                "Urdu",
                "POS",
                "revision",
                "English table",
                "concept POS",
                "review",
            ]
        )
        for collection in ["englishUr", "englishPhrases"]:
            for en, w, p, rev, *_ in db["extra"][collection]:
                k = pair(en, w)
                c = concepts.get(k, set())
                status = (
                    "no concept match"
                    if not c
                    else "unknown POS"
                    if p not in grammar
                    else "same POS"
                    if grammar[p] in c
                    else "check POS"
                )
                out.writerow(
                    [en, w, p, rev, int(k in direct), ",".join(sorted(c)), status]
                )
                stats[status] += 1
                seen.add(k)
    print(
        len(seen),
        len(seen & direct),
        len(seen & concepts.keys()),
        len((seen & concepts.keys()) - direct),
    )
    print(stats)
    assert len(seen) == 57813 and sum(stats.values()) == 57940


if __name__ == "__main__":
    build()
