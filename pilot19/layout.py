"""Detect outdented origin marks and split scripts at native resolution."""
import sys, json, time
from PIL import Image, ImageOps, ImageFilter
from scipy import ndimage
import numpy as np
from sample import OUT, LIMIT, save


def markers(ink, wide=False):
    strip = ink[:, : 1050 if wide else 580]
    dust = 4 if wide else 0
    cand = []
    for y, x in ndimage.find_objects(ndimage.label(strip, np.ones((3, 3)))[0]):
        a, b = x.start, x.stop
        if not (
            12 <= b - a <= 40
            and 24 <= y.stop - y.start <= 37
            and 385 < y.start < len(ink) - 430
        ):
            continue
        if strip[y, max(0, a - 32) : a].sum() > dust or strip[y, x].mean() < 0.39:
            continue
        if not strip[y, b + 4 : b + 105].any() or strip[y, b : b + 7].sum() > dust:
            continue
        cand.append((a, (y.start + y.stop) // 2, b))
    if not cand:
        return []
    # Outdents precede a repeating left margin of continuation lines.
    def quality(c):
        x, y, _ = c
        return sum(abs(x - a) < 39 for a, _, _ in cand) - x * 0.063

    x0 = max(cand, key=quality)[0]
    cluster = [c for c in cand if abs(c[0] - x0) < 43]
    return sorted(cluster, key=lambda c: c[1])


def fields(a, x, y, b):
    window = a[y - 17 : y + 16, :]
    gaps = np.where(np.diff(np.r_[False, ~window.any(axis=0), False]))[0].reshape(-1, 2)
    edges = [int((i + j) // 2) for i, j in gaps if j - i >= 20 and i >= b + 80]
    u = b + 6
    v = next(iter(edges), b + 190)
    h = next((z for z in edges if z > v + 43), v + 190)
    # A continuous horizontal headline typically distinguishes Nagari.
    z = a[y - 28 : y + 4, v:h]
    nag = bool(ndimage.binary_opening(z, np.ones((1, 54))).any())
    return u, v, h if nag else v


def pages(split):
    if split == "r":
        return json.loads((OUT / "replay.json").read_text())
    return json.loads(
        (OUT / ("plan-v.json" if split == "v" else "plan.json")).read_text()
    )["rows"]


def prepare(split):
    start = time.monotonic()
    rows = {}
    for name in pages(split):
        if name[0] != split:
            continue
        meta = json.loads((OUT / (name + ".json")).read_text())
        left, _, right, _ = meta["box"]
        top = meta["y"]
        im = Image.open(OUT / (name + ".png")).crop((left, 0, right, meta["size"][1]))
        ink = np.asarray(im) < 128
        marks = markers(ink, wide=split in ("v", "r"))
        print(name, len(marks), [m for m in marks if -60 <= m[1] - top < 1150])
        for j, (x, y, b) in enumerate(marks):
            if not 0 <= y - top < LIMIT:
                continue
            end = marks[j + 1][1] if j + 1 < len(marks) else None
            bottom = min((end - 47 if end else top + 2100), top + 2100)
            if bottom < y + 32:
                continue
            k = f"{name}-{y-top}"
            u, v, w = fields(ink, x, y, b)
            box = (max(x - 10, 0), y - 72, min(x + 1580, im.width), bottom + 23)

            def full(coords):
                l, t, r, f = coords
                return [left + l, t, left + r, f]

            boxes = dict(
                entry=box,
                mark=(x - 4, y - 22, b + 5, y + 22),
                ur=(u, y - 56, v, y + 48),
            )
            if v != w:
                boxes["hi"] = (v, y - 51, w, y + 40)
            # First Latin line can be raised beside large type. Follow the nearest valley.
            r = min(x + 1545, im.width)
            band = ink[y - 36 : y + 30, w:r]
            density = ndimage.uniform_filter1d(band.sum(1).astype(float), 5)
            br = y - 36 + int(density[30:60].argmin()) + 30
            boxes["body"] = (w, y - 52, r, br)
            if bottom > br + 20:
                boxes["rest"] = (box[0], br, r, bottom)
            rows[k] = dict(
                boxes={key: full(rect) for key, rect in boxes.items()},
                end=end,
                offset=y - top,
            )
            for field, rect in boxes.items():
                crop = im.crop(rect)
                if field == "rest" and br < y + 39:
                    crop.paste(255, (0, 0, w - box[0], min(crop.height, y + 39 - br)))
                crop.save(OUT / f"{k}-{field}.png")
                if field == "entry":
                    continue
                for kind, size in [("plain", 1), ("thin", 3)]:
                    pic = crop.filter(ImageFilter.MaxFilter(size)) if size > 1 else crop
                    ImageOps.expand(pic, 14, 255).save(OUT / f"{k}-{field}-{kind}.png")
    save(OUT / (split + "-boxes.json"), rows)
    print(len(rows), time.monotonic() - start)


if __name__ == "__main__":
    prepare(sys.argv[1])
