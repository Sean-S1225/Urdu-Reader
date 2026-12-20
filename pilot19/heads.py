"""Manual head boundaries for the third, head-only split. No recognition here."""
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from sample import OUT, LIMIT, save
from score import read
from layout import markers
from context import page

# right edges of Urdu, Nagari (zero if absent), first roman form,
# and vertical roman offsets relative to the detected origin.
EDGES = {
    "x1": [
        (300, 0, 532, -61, 3),
        (398, 0, 704, -58, 0),
        (232, 0, 388, -61, -6),
        (235, 0, 405, -60, -6),
    ],
    "x2": [(181, 395, 574, -44, 30), (180, 371, 498, -42, 26)],
    "x5": [
        (267, 496, 660, -44, 31),
        (271, 455, 616, -45, 30),
        (266, 473, 644, -45, 30),
        (265, 500, 691, -59, -3),
    ],
    "x6": [(281, 598, 799, -37, 28), (298, 590, 786, -38, 26)],
    "x8": [(320, 0, 570, -41, 30)],
}


def generate():
    rows = []
    for k in [f"x{i}" for i in range(1, 9)]:
        m = read(k)
        x, _, r, _ = m["box"]
        ms = [
            (x + l, v)
            for l, v, b in markers(np.asarray(page(k))[:, x:r] < 128, True)
            if 0 <= v - m["y"] < LIMIT
        ]
        assert len(ms) == len(EDGES.get(k, [])), (k, ms)
        for i, ((l, v), (u, h, e, a, b)) in enumerate(zip(ms, EDGES.get(k, []))):
            boxes = {
                "ur": [l + 42, v - 60, l + u, v + 56],
                "body": [l + (h or u), v + a, l + e, v + b],
            }
            if h:
                boxes["hi"] = [l + u, v - 55, l + h, v + 49]
            rows.append(dict(region=k, index=i, offset=v - m["y"], boxes=boxes))
    random.Random(188419).shuffle(rows)
    sheets = {
        s: Image.new("RGB", (w, len(rows) * 124), "white")
        for s, w in [("U", 430), ("UR", 784), ("R", 384), ("N", 396)]
    }
    font = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", 20)
    for j, row in enumerate(rows):
        crops = {}
        for f, box in row["boxes"].items():
            im = page(row["region"]).crop(box)
            crops[dict(ur="U", hi="N", body="R")[f]] = im
            name = "z%02d-%s" % (j + 1, f)
            im.save(OUT / (name + ".png"))
            for variant, pic in [
                ("plain", im),
                ("thin", im.filter(ImageFilter.MaxFilter(3))),
            ]:
                ImageOps.expand(pic, 14, 255).save(
                    OUT / (name + "-" + variant + ".png")
                )
        for s, sheet in sheets.items():
            draw = ImageDraw.Draw(sheet)
            draw.text((5, 124 * j + 46), str(j + 1), "#06476f", font=font)
            draw.line((0, 124 * j + 123, sheet.width, 124 * j + 123), "#ddd")
            for i, f in enumerate(s):
                if f in crops:
                    sheet.paste(
                        crops[f], (48 + i * 380, 124 * j + (124 - crops[f].height) // 2)
                    )
    for s, im in sheets.items():
        im.save(OUT / f"trial-{s}.png")
    save(OUT / "z-boxes.json", {"z%02d" % (j + 1): row for j, row in enumerate(rows)})


if __name__ == "__main__":
    generate()
