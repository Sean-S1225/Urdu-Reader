"""Local screening of example gaps, experimental drafts and morphology evidence."""
import csv, json
from collections import Counter, defaultdict
from pathlib import Path
from check14 import payload
from cross24 import OTHER, align, collect, norm, tokens

OUT = Path("reports/m35")
OUT.mkdir(exist_ok=True, parents=True)


def gaps(db):
    heads, examples = collect(db)
    links = {
        (r["hi"], r["ur"])
        for r in align(heads, db["notes"])
        if r["shared"] and not r["gender_conflict"]
    }
    contexts = {l: defaultdict(set) for l in OTHER}

    def record(l, text):
        for token in tokens(l, text):
            contexts[l][token].add(" ".join(text.split()))

    for l in OTHER:
        for text in examples[l]:
            record(l, text)
    for l, _, text, *_ in db["parallel"] + db["wiki"]:
        record(l, text)
    counts = Counter()
    with (OUT / (db["profile"] + "-contexts.tsv")).open("w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["hi", "ur", "Hindi texts", "Urdu texts"])
        for h, u in sorted(links):
            if len(tokens("hi", h)) != 1 or len(tokens("ur", u)) != 1:
                continue
            a, b = len(contexts["hi"][h]), len(contexts["ur"][u])
            w.writerow([h, u, a, b])
            counts["both" if a and b else "hi" if a else "ur" if b else "none"] += 1
            if a != b:
                counts["unequal"] += 1
    return counts


def drafts(l):
    # Keep complete drafts with an explicit reading-supported link for every token.
    def strict(r):
        return (
            r["draft"]
            and r["trace"]
            and all(t[-1] == "link+reading" for t in r["trace"])
        )

    def records(name):
        with open(f"reports/m24/{name}-{l}.jsonl") as f:
            yield from map(json.loads, f)

    rows = [r for r in records("candidates") if strict(r)]
    with (OUT / (l + "-screened.jsonl")).open("w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tests = [r for r in records("check") if r["draft"]]
    keep = [r for r in tests if strict(r)]
    return dict(
        screened=len(rows),
        before=len(tests),
        before_matches=sum(r["equal"] for r in tests),
        after=len(keep),
        after_matches=sum(r["equal"] for r in keep),
    )


def morphology():
    def read(name):
        with open("reports/" + name + ".tsv") as f:
            yield from csv.DictReader(f, delimiter="\t")

    evidence = {(r["lang"], r["line"], r["cell"]): r for r in read("m32/evidence")}
    counts = Counter()
    with (OUT / "forms.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow("lang lemma slot prediction reference evidence decision".split())
        for l in OTHER:
            for r in read("m33/" + l):
                ev = evidence.get((l, r["line"], r["cell"]))
                repeated = ev and ev["status"] in (
                    "repeated tagged",
                    "reviewed context",
                )
                same = r["outcome"] in ("repaired", "added")
                if same:
                    supported = (
                        repeated
                        and ev["choice"] == "table"
                        and r["new"] == ev["reference"]
                    )
                    label = "sourced with support" if supported else "source agreement"
                elif (
                    repeated and ev["choice"] == "rule" and r["new"] == ev["prediction"]
                ):
                    label = "generated with support, review conflict"
                else:
                    label = "hold for review"
                counts[label] += 1
                w.writerow(
                    [
                        l,
                        r["lemma"],
                        r["cell"],
                        r["new"],
                        r["reference"],
                        ev["status"] if ev else "",
                        label,
                    ]
                )
    return counts


if __name__ == "__main__":
    data = {
        "gaps": [
            gaps(payload(name)) for name in ("Lafz-web-preview.html", "Lafz.html")
        ],
        "drafts": {l: drafts(l) for l in OTHER},
        "forms": morphology(),
    }
    print(data)
    (OUT / "audit.json").write_text(json.dumps(data, indent=2))
