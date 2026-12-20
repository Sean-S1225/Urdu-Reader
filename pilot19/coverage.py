"""Post-lock geometry stress test on historical marker coordinates, no recognition."""
from sample import native, column, OUT, save
from layout import markers
from score import read
import numpy as np
from collections import defaultdict
import json, time


def run():
    old = defaultdict(list)
    rows = json.loads((OUT.parent / "m13/boxes.json").read_text())
    labeled = set(map(int, json.loads((OUT.parent / "m17/order.json").read_text())))
    m13 = len(rows)
    rows += list(json.loads((OUT.parent / "m17/fresh.json").read_text()).values())
    selected = {(m["v"], m["p"]): k for k, m in read("plan-v")["rows"].items()}
    for i, (v, p, x, y, _) in enumerate(rows, 1):
        old[(v, p)].append((x, y, i in labeled or i > m13))
    assert not set(old) & set(selected)
    results = {}
    for (v, p), coords in sorted(old.items()):
        start = time.monotonic()
        im = native(v, p)
        elapsed = time.monotonic() - start
        actual = np.asarray(im) < 128
        ref = [
            (round(x * im.height / 2250), round(y * im.height / 2250))
            for x, y, _ in coords
        ]
        counts = {}
        for method in ["narrow", "wide", "overlap"]:
            wide = method != "narrow"
            marks = []
            for side in "LR":
                left, right = column(im, side)
                if method == "overlap" and side == "R":
                    left = max(0, left - 85)
                marks.extend(
                    (x + left, y) for x, y, _ in markers(actual[:, left:right], wide)
                )
            hits = [
                any(abs(x - a) <= 25 and abs(y - b) <= 18 for a, b in marks)
                for x, y in ref
            ]
            counts[method] = [
                sum(hits),
                len(marks),
                sum(hit and c[2] for hit, c in zip(hits, coords)),
            ]
        results[f"{v}-{p}"] = dict(
            n=len(ref), labeled=sum(c[2] for c in coords), **counts
        )
        print(
            v,
            p,
            len(ref),
            counts,
            round(elapsed, 3),
            round(time.monotonic() - start - elapsed, 3),
            flush=True,
        )
    save(OUT / "geometry-breakdown.json", results)


if __name__ == "__main__":
    run()
