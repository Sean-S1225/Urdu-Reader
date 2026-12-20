"""Exploratory, after unblinding. Reuse the fixed validation detector on all 16 bands."""
from sample import OUT, save
from layout import prepare
from score import read, page, machine
from collections import Counter
import sys


def images():
    mapping = {
        f"r{i+1:02}": k
        for i, k in enumerate(k for k in read("plan-v")["rows"] if k[0] in "tv")
    }
    for alias, k in mapping.items():
        src = "recovered" if k == "v4" else k
        meta = read(src)
        save(OUT / (alias + ".json"), dict(**meta, source=src))
        dest = OUT / (alias + ".png")
        if not dest.exists():
            dest.symlink_to(src + ".png")
    save(OUT / "replay.json", mapping)
    prepare("r")


def report():
    mapping = read("replay")
    runs = {r: {} for r in "ABCD"}
    for tag in ["test", "validation"]:
        readers = read(tag + "-predictions")
        for role in runs:
            runs[role].update(
                readers["C-replay" if tag == "validation" and role == "C" else role]
            )
    for model in ["hybrid", "tess", "latin", "en"]:
        for style in ["mixed"] if model == "hybrid" else ["plain", "thin"]:
            runs[model + "-" + style] = {
                mapping[k]: v for k, v in machine("r", model, style).items()
            }
    report = {}
    for label in "AB":
        for name, results in runs.items():
            if name == label:
                continue
            details = {k: page(rows, results[k]) for k, rows in runs[label].items()}
            total = Counter()
            for c in details.values():
                total.update(c)
            report[label + "/" + name] = dict(**details, all=total)
            print(
                label,
                name,
                *(
                    total[f]
                    for f in [
                        "entries",
                        "start",
                        "extra",
                        "origin",
                        "ur",
                        "ur_key",
                        "hi",
                        "hi_key",
                        "hi_n",
                        "hi_absent_fp",
                        "roman",
                        "roman_key",
                        "tail",
                        "whole",
                        "del",
                        "ins",
                        "sub",
                        "edits",
                        "chars",
                        "notes",
                        "unknown",
                    ]
                ),
            )
    save(OUT / "replay-scores.json", report)
    save(OUT / "replay-predictions.json", runs)


if __name__ == "__main__":
    if sys.argv[1] == "cut":
        images()
    else:
        report()
