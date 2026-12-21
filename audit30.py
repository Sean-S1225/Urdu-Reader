"""Count source examples separately from conversions and trace M26 conflicts to source cells."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from check14 import payload
from cross24 import collect, grouped, OTHER
from morphology26 import reference, source
from english import normalize

OUT = Path("reports/m30")


def examples(db):
    public = db["profile"] == "web"
    links = defaultdict(lambda: defaultdict(set))
    bare = defaultdict(set)

    def add(l, t, en):
        text = " ".join(t.split())
        if en.strip():
            links[l][text].add(en.strip())
        else:
            bare[l].add(text)

    for e in db["entries"]:
        for s in e["s"]:
            for x in s["x"]:
                add(e["l"], x[0], x[1])
    for l, _, t, _, _, en, *_ in db["parallel"]:
        add(l, t, en)
    for l, _, t, *_ in db["wiki"]:
        add(l, t, "")
    en = {l: set().union(*links[l].values()) for l in OTHER}
    shared = en["ur"] & en["hi"]
    print(
        db["profile"], "unique English", len(en["ur"] | en["hi"]), "shared", len(shared)
    )
    for l in OTHER:
        texts = set(links[l]) | bare[l]
        print(
            l,
            "native",
            len(texts),
            "English paired",
            len(links[l]),
            "native only",
            len(texts - set(links[l])),
            "unique English",
            len(en[l]),
            "exclusive English",
            len(en[l] - shared),
            "native with shared English",
            sum(bool(s & shared) for s in links[l].values()),
        )
        if public:
            rows = list(map(json.loads, open(f"reports/m24/candidates-{l}.jsonl")))
            assert {" ".join(r["text"].split()) for r in rows} == texts
            print(
                "drafts",
                sum(bool(r["draft"]) for r in rows),
                "withheld",
                sum(not r["draft"] for r in rows),
            )
    if public:
        _, ex = collect(db)
        gs = grouped(ex)
        keys = gs["ur"].keys() & gs["hi"].keys()
        print(
            "M24 first citation",
            len(keys),
            "one-to-one",
            sum(len(gs["ur"][k]) == len(gs["hi"][k]) == 1 for k in keys),
        )


def category(l, r, sg):
    w = r["lemma"]
    if r["pos"] == "verb":
        if r["prediction"].replace("\u200c", "") in r["reference"]:
            return "joiner"
        return "compound_reference"
    if l == "hi":
        if w.endswith("्"):
            return "halant"
        if w.endswith("ः"):
            return "visarga"
        if sg and w not in sg:
            return "reference_head"
        if r["family"] == "m-aa":
            return "aa_class"
        if w == "नकसुरापन":
            return "stem"
        if r["cell"] == "direct plural":
            return "plural_class"
        return "stem"
    if sg and w not in sg:
        return "reference_head"
    if w.endswith("یا"):
        return "ya_spelling"
    if w.endswith("ع") and w + "ے" in r["reference"]:
        return "ain_class"
    if r["family"] == "m-aa":
        return "aa_class"
    if r["cell"] == "direct plural":
        return "plural_class"
    return "stem"


def audit(db, l):
    index = defaultdict(list)
    for e in db["entries"]:
        if e["k"] == {"ur": "Reader", "hi": "Hindi"}[l]:
            for s in e["s"]:
                index[s["i"]].append(e)
    conflicts = defaultdict(list)
    for split in ["test", "dev"]:
        for r in map(json.loads, open(f"reports/m26/{l}-{split}.jsonl")):
            if r["status"] == "conflict":
                conflicts[r["line"]].append(dict(r, split=split))
    totals = Counter()
    with (OUT / (l + "-conflicts.tsv")).open("w") as dest:
        writer = csv.writer(dest, delimiter="\t")
        writer.writerow(
            "split line lemma family cell prediction reference singular category visible_grid linked_forms".split()
        )
        path = source("kaikki" if l == "ur" else "hindi", l + ".jsonl")
        for i, row in enumerate(map(json.loads, path.open()), 1):
            if i not in conflicts:
                continue
            sg = reference(l, row).get(frozenset(["direct", "singular"]), set())
            entries = [e for sense in row["senses"] for e in index[sense.get("id")]]
            forms = {normalize(l, w) for e in entries for w, _ in e["f"]}
            for r in conflicts.pop(i):
                assert normalize(l, row["word"]) == r["lemma"]
                refs = set(r["reference"])
                cat = category(l, r, sg)
                grid = any(e.get("grid") for e in entries)
                matched = sorted(forms & refs)
                totals[r["split"], cat, grid, bool(matched)] += 1
                writer.writerow(
                    [
                        r[k]
                        for k in (
                            "split",
                            "line",
                            "lemma",
                            "family",
                            "cell",
                            "prediction",
                        )
                    ]
                    + [
                        " / ".join(sorted(refs)),
                        " / ".join(sorted(sg)),
                        cat,
                        int(grid),
                        ", ".join(matched),
                    ]
                )
    assert not conflicts
    for split in ["test", "dev"]:
        counts = Counter()
        for (s, c, g, f), n in totals.items():
            if s == split:
                counts[c] += n
        print(l, split, counts)
        print(
            "exposed grids",
            [(c, n) for (s, c, g, f), n in totals.items() if s == split and g],
            "links",
            [(c, n) for (s, c, g, f), n in totals.items() if s == split and f],
        )


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    web = payload("Lafz-web-preview.html")
    examples(web)
    examples(payload("Lafz.html"))
    for l in OTHER:
        audit(web, l)
