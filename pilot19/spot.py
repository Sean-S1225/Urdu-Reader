"""Whole-word retrieval without OCR. Compare crop pixels before opening labels."""
import json, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import label, gaussian_filter, find_objects
from score import exact, key, read
from sample import OUT, save


def describe(im, sigma):
    mask = np.asarray(im.convert("L")) < 128
    lab, _ = label(mask, np.ones((3, 3)))
    keep = np.zeros(lab.max() + 1, bool)
    sizes = np.bincount(lab.ravel())
    for i, (y, x) in enumerate(find_objects(lab), 1):
        if (
            y.stop > mask.shape[0] * 0.16
            and y.start < mask.shape[0] * 0.84
            and sizes[i] >= 10
        ):
            keep[i] = True
    mask = keep[lab]
    yy, xx = np.where(mask)
    if not len(xx):
        return np.zeros(160 * 56), 0
    patch = Image.fromarray(
        mask[yy.min() : yy.max() + 1, xx.min() : xx.max() + 1].astype("uint8") * 255
    )
    a = np.asarray(patch.resize((160, 56)), dtype="float32")
    v = gaussian_filter(a, sigma).ravel()
    return v / max(1, np.linalg.norm(v)), patch.width / patch.height


def rank(images, sigma):
    v, w = zip(*(describe(im, sigma) for im in images))
    a = np.stack(v)
    s = a @ a.T
    w = np.asarray(w)
    s *= np.minimum.outer(w, w) / np.maximum(np.maximum.outer(w, w), 1e-6)
    np.fill_diagonal(s, -1)
    return s


def sheet(images, rows):
    # One direction per pair. Show the strongest repeat and strongest distractor.
    groups = [[r for r in rows if r["hit"] == flag] for flag in (True, False)]
    canvas = Image.new("RGB", (820, 288), "white")
    d = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", 16)
    for j, group in enumerate(groups):
        if not group:
            continue
        r = max(group, key=lambda x: x["score"])
        d.text(
            (12, 144 * j),
            ("Same draft spelling" if not j else "Different draft spellings")
            + f"    similarity {r['score']:.3f}",
            font=font,
            fill="#125477",
        )
        for i, idx in enumerate((r["i"], r["j"])):
            im = images[idx]
            canvas.paste(im, (i * 410 + (410 - im.width) // 2, 144 * j + 24))
    canvas.save(OUT / "word-pairs.png")


def native_crops(ids, paths):
    """Attempt re-segmentation at the 500 existing locations. Keep misses."""
    from sample import native, column
    from layout import markers, fields
    from collections import defaultdict

    bypage = defaultdict(list)
    old = json.loads((OUT.parent / "m13/boxes.json").read_text())
    for i, n in enumerate(ids):
        v, p, x, y, _ = old[int(n) - 1]
        bypage[v, p].append((i, x, y))
    crops = list(paths)
    coords = {}
    for (v, p), points in bypage.items():
        im = native(v, p)
        mask = np.asarray(im) < 128
        marks = []
        for side in "LR":
            l, r = column(im, side)
            marks.extend((x + l, y, b + l) for x, y, b in markers(mask[:, l:r], True))
        for i, a, t in points:
            x0, y0 = round(a * im.height / 2250), round(t * im.height / 2250)
            near = [m for m in marks if abs(m[0] - x0) <= 25 and abs(m[1] - y0) <= 18]
            if len(near) != 1:
                continue
            x, y, b = near[0]
            l, r, _ = fields(mask, x, y, b)
            rect = (l, y - 56, r, y + 48)
            coords[ids[i]] = [v, p, *rect]
            crops[i] = OUT / f"prior-{ids[i]}.png"
            im.crop(rect).save(crops[i])
    assert len(set(map(tuple, coords.values()))) == len(coords)
    save(OUT / "prior-boxes.json", coords)
    print(len(coords), "native substitutions")
    return crops


def score(dataset):
    if dataset != "manual":
        ids = [
            s.split("\t")[0]
            for s in Path("raw/platts-heads.tsv").read_text().splitlines()
        ]
        paths = [OUT.parent / "m17/head" / f"{i}.png" for i in ids]
    else:
        ids = list(read("u-boxes")) + list(read("z-boxes"))
        paths = [OUT / f"{i}-ur.png" for i in ids]
    if dataset == "native":
        paths = native_crops(ids, paths)
    images = [Image.open(p).convert("L") for p in paths]
    start = time.monotonic()
    sims = {sigma: rank(images, sigma) for sigma in (1.25, 4)}
    print(dataset, len(ids), round(time.monotonic() - start, 3), "s")
    if dataset != "manual":
        labels = {
            "draft": [
                s.split("\t")[1]
                for s in Path("raw/platts-heads.tsv").read_text().splitlines()
            ]
        }
        boxes = json.loads((OUT.parent / "m13/boxes.json").read_text())
        pages = [boxes[int(i) - 1][:2] for i in ids]
    else:
        items = {r["id"]: r for r in read("cross") + read("new-cross")}
        labels = {r: [items[i]["values"][r][0] for i in ids] for r in "AB"}
        pages = [items[i]["page"] for i in ids]
    report = {}
    for name, heads in labels.items():
        for relaxed in [False, True]:
            terms = [key(t, "ur") if relaxed else t for t in heads]
            targets = [
                [j for j, b in enumerate(terms) if i != j and exact(a, b) and a]
                for i, a in enumerate(terms)
            ]
            for sigma, s in sims.items():
                rows = []
                for i, j in enumerate(s.argmax(1).tolist()):
                    rows.append(
                        dict(
                            i=i,
                            j=j,
                            hit=j in targets[i],
                            repeat=bool(targets[i]),
                            score=round(float(s[i, j]), 6),
                        )
                    )
                k = f"{name}-{relaxed}-{sigma}"
                print(
                    k,
                    "possible",
                    sum(map(bool, targets)),
                    "cross-page",
                    sum(
                        any(pages[i] != pages[j] for j in js)
                        for i, js in enumerate(targets)
                    ),
                    "correct",
                    sum(r["hit"] for r in rows),
                    "at .85 correct/false",
                    *[
                        sum(r["hit"] == flag and r["score"] >= 0.85 for r in rows)
                        for flag in (True, False)
                    ],
                )
                report[k] = rows
                if k == "A-False-1.25":
                    sheet(images, rows)
    save(OUT / f"spot-{dataset}.json", dict(ids=ids, results=report))


if __name__ == "__main__":
    for dataset in ["manual", "index", "native"]:
        score(dataset)
