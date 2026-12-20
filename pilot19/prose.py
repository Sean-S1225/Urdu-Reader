"""Nine lines each from the three no-start bands. Separate exploratory test."""
from score import read, editops, strict
from sample import OUT, save
from PIL import Image, ImageFilter, ImageOps
from collections import Counter
import re, sys

BOUNDS = {"p1": ("t8", -4, 441), "p2": ("v2", 22, 465), "p3": ("v3", 10, 457)}


def cut():
    boxes = {}
    for name, (k, u, v) in BOUNDS.items():
        m = read(k)
        x, _, r, _ = m["box"]
        coords = [x + 60, m["y"] + u, min(r, x + 1600), m["y"] + v]
        im = Image.open(OUT / (k + ".png")).crop(coords)
        boxes[name] = dict(page=k, boxes=dict(rest=coords))
        im.save(OUT / f"{name}-rest.png")
        for kind, part in [
            ("plain", im),
            ("thin", im.filter(ImageFilter.MaxFilter(3))),
        ]:
            ImageOps.expand(part, 14, 255).save(OUT / f"{name}-rest-{kind}.png")
    save(OUT / "p-boxes.json", boxes)


def score():
    t, p = read("p-tess"), read("p-paddle")
    runs = {r: read("prose" + r) for r in "ABC"}
    for mode in ["plain", "thin"]:
        runs["tess-" + mode] = {
            k: t[f"{k}-rest-{mode}"][0].strip().splitlines() for k in BOUNDS
        }
        for lang in ["latin", "en"]:
            runs[lang + "-" + mode] = {
                k: [s.strip() for s, _ in p[f"{k}-rest-{lang}-{mode}"]] for k in BOUNDS
            }
    totals = {}
    for name, hyp in runs.items():
        if name == "A":
            continue
        out = Counter()
        for k in BOUNDS:
            a, b = runs["A"][k], hyp[k]
            u, v = [strict(" ".join(s.strip() for s in lines)) for lines in (a, b)]
            out["exact_lines"] += sum(
                strict(x) == strict(y) and "�" not in x + y for x, y in zip(a, b)
            )
            out["chars"] += len(u)
            ops = editops(u, v)
            out.update(ops)
            out[k] = sum(ops.values())
            out["edits"] += out[k]
            out["unknown"] += v.count("�")
        totals[name] = out
        print(name, out)
    save(OUT / "prose-scores.json", totals)


if __name__ == "__main__":
    if sys.argv[1] == "cut":
        cut()
    else:
        score()
