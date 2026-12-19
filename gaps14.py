"""Prioritize the complete M13 queues without promoting any candidate by frequency."""
from collections import Counter, defaultdict
import csv, json
from pathlib import Path
from frequency import norm
from editions import ROOT
from coverage13 import inventory


def review(l):
    h, f, t = inventory(l)
    options = defaultdict(list)
    for p in [
        "reader6/Editorial",
        "extended/ExtendedUrdu",
        "extended/ExtendedHindi",
        "reader5/Terminology",
    ]:
        for row in map(json.loads, Path("reports/" + p + ".jsonl").open()):
            if row["kind"] == "sense" and row["language"] == l:
                options[norm(l, row["word"])].append(row["pack"])
    aliases = defaultdict(set)
    for w in h:
        bare = w.replace(" ", "") if l == "ur" else w.replace("़", "")
        if w != bare:
            aliases[bare].add(w)
    new = defaultdict(set)
    for en, w, *_ in json.loads((ROOT / ("english" + l.title() + ".json")).read_text()):
        new[w].add(en)
    old = (
        {
            norm(l, x["draft"])
            for x in csv.DictReader(open("reports/m13/platts.tsv"), delimiter="\t")
        }
        if l == "ur"
        else {r[0] for r in json.loads((ROOT / "sagar.json").read_text())}
    )
    stats = Counter()
    with open("reports/m13/" + l + "-gaps.tsv") as src, (
        ROOT / (l + "-triage.tsv")
    ).open("w") as dest:
        wr = csv.writer(dest, delimiter="\t")
        wr.writerow(
            [
                "key",
                "lemma",
                "count",
                "optional",
                "alternatives",
                "linked from",
                "historical",
                "route",
            ]
        )
        for row in list(csv.reader(src, delimiter="\t"))[1:]:
            w, base, _, count = row[:4]
            route = (
                "optional"
                if options[w]
                else "variant"
                if aliases[w]
                else "edition"
                if new[w]
                else "lemma variant"
                if base != w and aliases[base]
                else "historical"
                if w in old
                else "unresolved"
            )
            stats[route] += 1
            wr.writerow(
                [
                    w,
                    base,
                    count,
                    ",".join(sorted(set(options[w]))),
                    ",".join(sorted(aliases[w])),
                    ",".join(sorted(new[w])),
                    int(w in old),
                    route,
                ]
            )
    print(l, stats)
    if l == "ur":
        with (ROOT / "editorial.tsv").open("w") as out:
            seen = set()
            for r in map(json.loads, open("reports/reader6/Editorial.jsonl")):
                if r["kind"] != "sense":
                    continue
                w = norm(l, r["word"])
                if new[w]:
                    print(w, r["gloss"], ",".join(sorted(new[w])), sep="\t", file=out)
                    seen.add(w)
            print("editorial overlap", len(seen))


if __name__ == "__main__":
    for l in ["ur", "hi"]:
        review(l)
