"""Compare the actual imported Reader 4 and Reader 5 ZIPs with individual options."""
from reader5 import REPORT, archive, NAMES, ROOT
from scoring import accepts
from compare import read, rank
from integration import run_test
import json
import cases, corpus


def save(name, value):
    (REPORT / (name + ".json")).write_text(
        json.dumps(value, ensure_ascii=False, indent=1)
    )


corpus.prepare()
groups = ["cases", "modern-dev", "dev"]
tests = {k: read(k) for k in groups}
queries = list(dict.fromkeys(c["surface"] for group in tests.values() for c in group))
save("queries", queries)
for name in NAMES:
    targets = set()
    for row in map(json.loads, (REPORT / (name + ".jsonl")).open()):
        if row["kind"] == "sense":
            if row["source"] != "kaikki":
                targets.add((row["word"], row["word"]))
        elif row["source"].startswith("lexicon/"):
            targets.add((row["surface"], row["lemma"]))
    save("test-" + name, sorted(targets))
run_test(
    "lookup5.mjs",
    [("Baseline", ROOT / "Urdu-Reader-4.zip")]
    + [(name, archive(name)) for name in NAMES],
)
for name in NAMES:
    misses = read("reader5/misses-" + name)
    print(name, len(read("reader5/test-" + name)), "misses", len(misses), misses[:5])
scores = {}
for mode in [
    "Baseline",
    "Reader",
    "Reader-Terminology",
    "Reader-Terminology-Editorial",
]:
    outputs = dict(zip(queries, read("reader5/" + mode + "-results"), strict=True))
    scores[mode] = {}
    for key, group in tests.items():
        ranks = []
        for c in group:
            lookup = outputs[c["surface"]]
            if key == "cases":
                if c["lemma"] == "-":
                    assert not lookup["hits"], c
                    continue
                n = next(
                    (
                        i
                        for i, h in enumerate(lookup["hits"], 1)
                        if h["word"] == c["lemma"]
                        and any(accepts(c, d) for d in h["defs"])
                    ),
                    0,
                )
            else:
                n = rank(c, lookup)
            ranks.append(n)
        scores[mode][key] = ranks
        print(mode, key, len(ranks), sum(bool(n) for n in ranks), ranks.count(1))
save("ranks", scores)
