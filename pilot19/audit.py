"""Report matched-only and end-to-end scores separately and retain disagreements."""
from score import editops, FIELDS, BLANK, read, align, exact, page, strict
from sample import OUT, save, sha
from collections import Counter
import csv, gzip
from pathlib import Path


def compare(tag):
    runs = read(tag + "-predictions")
    scores = read(tag + "-scores")
    totals = Counter()
    disputes = []
    table = []
    for key, a in runs["A"].items():
        b = runs["B"][key]
        assert len(a) == len(b) and all(
            abs(row[0] - other[0]) <= 32 for row, other in zip(a, b)
        )
        for i, (u, v) in enumerate(zip(a, b)):
            fields = [f for f, x, y in zip(FIELDS, u[1:6], v[1:6]) if not exact(x, y)]
            if fields or u[-1] or v[-1]:
                disputes.append(dict(region=key, index=i, fields=fields, A=u, B=v))
            totals["ref_notes"] += bool(u[-1] or v[-1])
            totals["ref_diff"] += bool(fields)
            totals["ref_fields"] += len(fields)
            totals["ref_review"] += bool(fields or u[-1] or v[-1])
            c = dict(enumerate(align(a, runs["C"][key])))[i][1]
            if c is not BLANK and not fields:
                totals["agreed_covered"] += 1
                totals["agreed_hit"] += page([u], [c])["whole"]
            if "D" in runs:
                d = dict(enumerate(align(a, runs["D"][key])))[i][1]
                if c is not BLANK and d is not BLANK:
                    totals["both"] += 1
                    eq = page([c], [d])["whole"]
                    totals["dual_exact"] += eq
                    totals["dual_clean"] += eq and not (c[-1] or d[-1])
                    totals["dual_disputed"] += eq and bool(fields)
        for name, hyp in runs.items():
            if name == "A":
                continue
            counts = scores["A/" + name][key]
            table.append(dict(region=key, system=name, **counts))
    print(tag, totals)
    for name in runs:
        if name == "A":
            continue
        cc = Counter()
        for k, a in runs["A"].items():
            for u, v in align(a, runs[name][k]):
                if u is not BLANK and v is not BLANK:
                    cc.update(page([u], [v]))
        e = scores["A/" + name]["all"]
        print(
            name,
            *(
                e.get(f, 0)
                for f in [
                    "start",
                    "ur",
                    "ur_key",
                    "hi",
                    "hi_n",
                    "roman",
                    "roman_key",
                    "tail",
                    "whole",
                    "notes",
                    "clean",
                    "unknown",
                    "del",
                    "ins",
                    "sub",
                    "edits",
                    "chars",
                ]
            ),
            "matched",
            *(cc[f] for f in ["hi_n", "edits", "chars", "del", "ins", "sub"])
        )
    save(OUT / (tag + "-disputes.json"), disputes)
    keys = list(dict.fromkeys(k for row in table for k in row))
    with (OUT / (tag + "-pages.tsv")).open("w") as f:
        w = csv.DictWriter(f, fieldnames=keys, delimiter="\t", restval=0)
        w.writeheader()
        w.writerows(table)


def pins():
    models = (
        list(OUT.glob("*.onnx"))
        + list(OUT.glob("*.yml"))
        + [OUT / "hin.traineddata"]
        + list((OUT.parent / "m16").glob("*.traineddata.gz"))
    )
    paths = sorted(models)
    save(OUT / "models.json", {str(p): sha(p) for p in paths})
    patterns = ["*[ABCD].json", "shuffle[EF].json", "[UNR]*[12].json", "trial*.json"]
    files = sorted({p for pat in patterns for p in OUT.glob(pat)})
    save(OUT / "readers-all.json", {p.name: sha(p) for p in files})
    for path, digest in read("models").items():
        assert sha(Path(path)) == digest
    assert (
        gzip.decompress((OUT / "hin.traineddata.gz").read_bytes())
        == (OUT / "hin.traineddata").read_bytes()
    )


def words():
    runs = read("replay-predictions")
    for name in ["C", "hybrid-mixed", "tess-plain"]:
        counts = Counter()
        for k, rows in runs["A"].items():
            for a, b in align(rows, runs[name][k]):
                x, y = (strict(z[5]).split() for z in [a, b])
                counts["n"] += len(x)
                counts.update(editops(x, y))
        print(name, "words", counts)


if __name__ == "__main__":
    for tag in ["dev", "test", "validation"]:
        compare(tag)
    pins()
    words()
