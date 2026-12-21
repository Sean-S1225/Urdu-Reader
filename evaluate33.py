"""Replay the source comparison while isolating newly covered cells."""
from collections import Counter, defaultdict
import csv, json
from pathlib import Path
from morphology26 import source, TOKEN, reference, partition
from audit31 import clean
from coverage13 import wikirows
from morphology33 import baseline, predict

OUT = Path("reports/m33")


def evaluate(l):
    path = source("kaikki" if l == "ur" else "hindi", l + ".jsonl")
    counts = Counter()
    groups = defaultdict(Counter)
    with (OUT / (l + ".tsv")).open("w") as file:
        w = csv.writer(file, delimiter="\t")
        w.writerow(
            "line lemma pos gender split family cell old new reference outcome".split()
        )
        for i, r in enumerate(map(json.loads, path.open()), 1):
            word = clean(l, r["word"])
            pos = r["pos"]
            if (
                r.get("lang_code") != l
                or pos not in ("noun", "adj", "verb")
                or not word
                or (" " in word and pos != "verb")
                or not all(TOKEN[l].fullmatch(t) for t in word.split())
                or any(s.get("form_of") for s in r.get("senses", []))
            ):
                continue
            heads = [
                h.get("args", {})
                for h in r.get("head_templates", [])
                if h["name"] == l + "-" + pos
            ]
            if len(heads) != 1:
                continue
            gender = heads[0].get("1")
            _, old = baseline(l, word, pos, gender)
            family, new = predict(l, word, pos, gender)
            assert old.keys() <= new.keys()
            if not new:
                continue
            refs = reference(l, r)
            for cell, v in new.items():
                targets = refs.get(frozenset(cell.split()), set())
                a = old.get(cell)
                if not targets:
                    status = "unscored" if a is not None else "new-unscored"
                elif a is None:
                    status = "added" if v in targets else "added-conflict"
                elif a in targets:
                    status = "agree" if v in targets else "regression"
                elif v in targets:
                    status = "repaired"
                else:
                    status = "conflict"
                counts[status] += 1
                groups[family][status] += 1
                if a != v or status == "conflict":
                    w.writerow(
                        [
                            i,
                            word,
                            pos,
                            gender,
                            partition(l, word),
                            family,
                            cell,
                            a,
                            v,
                            " / ".join(sorted(targets)),
                            status,
                        ]
                    )
    print(l, counts)
    with (OUT / (l + ".tsv")).open() as f:
        disputed = {
            r[k]
            for r in csv.DictReader(f, delimiter="\t")
            if r["outcome"] == "regression" and r["cell"] == "oblique plural"
            for k in ("old", "new")
        }
    evidence = dict.fromkeys(sorted(disputed), 0)
    if disputed:
        for word, n, _, _ in wikirows(l):
            if word in evidence:
                evidence[word] += n
    return dict(counts=counts, groups=groups, regression_oblique_tokens=evidence)


def previous_evidence():
    from review31 import rows

    outcomes = {
        (l, r["line"], r["cell"]): r
        for l in ("hi", "ur")
        for r in rows(OUT / (l + ".tsv"))
    }
    checks = Counter()
    for r in rows("reports/m32/evidence.tsv"):
        if r["status"] not in ("repeated tagged", "reviewed context"):
            continue
        result = outcomes[r["lang"], r["line"], r["cell"]]
        assert result["old"] == r["prediction"]
        if r["choice"] == "rule":
            match = result["new"] == result["old"]
        else:
            assert r["choice"] == "table"
            match = result["new"] in r["reference"].split(" / ")
        checks[r["choice"] + ("-matched" if match else "-unmatched")] += 1
    print(checks)
    return checks


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {l: evaluate(l) for l in ("hi", "ur")}
    summary["prior_evidence"] = previous_evidence()
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
