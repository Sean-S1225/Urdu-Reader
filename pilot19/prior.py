"""Paired segmentation diagnostic on the existing 500, never part of test."""
from sample import OUT, save
from score import read, exact
from PIL import Image, ImageFilter, ImageOps
from pathlib import Path
import sys, json


def cut():
    boxes = {}
    for n, (_, _, *rect) in read("prior-boxes").items():
        boxes["q" + n] = dict(boxes=dict(ur=rect))
        im = Image.open(OUT / f"prior-{n}.png")
        for variant, patch in [
            ("plain", im),
            ("thin", im.filter(ImageFilter.MaxFilter(3))),
        ]:
            ImageOps.expand(patch, 14, 255).save(OUT / f"q{n}-ur-{variant}.png")
    save(OUT / "q-boxes.json", boxes)


def score():
    sys.path.insert(0, str(Path.cwd()))
    from benchmark16 import ur

    ref = dict(
        line.split("\t")
        for line in Path("raw/platts-heads.tsv").read_text().splitlines()
    )
    old = json.loads((OUT.parent / "m17/head.json").read_text())
    t = read("q-tess")
    spot = read("spot-native")
    for mode in ["old", "plain", "thin"]:
        pred = {
            n: old[n] if mode == "old" else t.get(f"q{n}-ur-{mode}", [""])[0].strip()
            for n in ref
        }
        print(
            mode,
            len(ref),
            sum(exact(v, pred[n]) for n, v in ref.items()),
            sum(ur(v) == ur(pred[n]) for n, v in ref.items()),
            "blank",
            sum(not v for v in pred.values()),
        )
        for rule in ["shape", "same OCR", "other variant"]:
            hits = []
            for r in spot["results"]["draft-False-1.25"]:
                i, j = [spot["ids"][r[a]] for a in "ij"]
                if r["score"] < 0.85:
                    continue
                if rule == "same OCR" and not (pred[i] and exact(pred[i], pred[j])):
                    continue
                if rule == "other variant" and not (
                    pred[i] and exact(pred[i], t.get(f"q{j}-ur-thin", [""])[0])
                ):
                    continue
                hits.append((r["hit"], exact(pred[i], ref[i])))
            print(
                rule,
                len(hits),
                "matching labels",
                sum(h[0] for h in hits),
                "matching OCR",
                sum(h[1] for h in hits),
            )


if __name__ == "__main__":
    cut() if sys.argv[1] == "cut" else score()
