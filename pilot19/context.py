"""Matched visual conditions on 37 previously studied heads, using image pixels only."""
from PIL import Image, ImageDraw, ImageFont
from sample import OUT, save
from score import read
from functools import lru_cache

# Measured offsets from the right side of each isolated Urdu strip.
# Nagari/Latin boundary (zero when absent), Latin end, vertical limits in strip.
BOUNDS = [
    (0, 195, 14, 91),
    (0, 179, 9, 83),
    (0, 173, 9, 86),
    (166, 320, 10, 90),
    (274, 473, 0, 77),
    (419, 714, 8, 89),
    (272, 467, 0, 80),
    (0, 222, 14, 90),
    (179, 345, 8, 97),
    (0, 282, -10, 50),
    (202, 371, 10, 86),
    (247, 460, 8, 96),
    (0, 282, 8, 81),
    (265, 480, 11, 81),
    (274, 529, 10, 91),
    (0, 76, 12, 82),
    (0, 300, 7, 84),
    (147, 288, 15, 84),
    (153, 340, 9, 95),
    (303, 524, 0, 70),
    (0, 222, 21, 90),
    (0, 120, 8, 70),
    (149, 244, 3, 60),
    (0, 155, 39, 98),
    (0, 132, -8, 52),
    (234, 455, 12, 96),
    (269, 467, 7, 87),
    (0, 262, 0, 52),
    (194, 391, 13, 88),
    (0, 217, 14, 99),
    (232, 444, 16, 85),
    (229, 397, 8, 88),
    (0, 275, 12, 90),
    (245, 458, 9, 81),
    (190, 380, 9, 90),
    (268, 478, 0, 80),
    (449, 832, 15, 101),
]


@lru_cache(maxsize=1)
def page(name):
    return Image.open(OUT / f"{name}.png").convert("L")


def generate():
    coords = {}
    ids = read("u-boxes")
    assert len(ids) == len(BOUNDS)
    sheets = {
        kind: [Image.new("RGB", (width, 19 * 124), "white") for _ in range(2)]
        for kind, width in [
            ("U", 880),
            ("UR", 880),
            ("UN", 900),
            ("UNR", 1350),
            ("R", 530),
            ("N", 540),
        ]
    }
    font = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", 20)
    for n, (mid, end, upper, lower) in enumerate(BOUNDS, 1):
        row = ids[str(n)]
        src = "recovered" if row["region"] == "v4" else row["region"]
        l, t, r, b = row["boxes"]["ur"]
        boxes = {"U": [l, t, r, b], "R": [r + mid, t + upper, r + end, t + lower]}
        if mid:
            boxes["N"] = [r, t, r + mid, b]
        coords[str(n)] = dict(src=src, boxes=boxes)
        for kind, pair in sheets.items():
            index, y = divmod(n - 1, 19)
            im = pair[index]
            top = y * 124
            draw = ImageDraw.Draw(im)
            draw.text((6, top + 45), str(n), "#06476f", font=font)
            draw.line((0, top + 123, im.width, top + 123), "#ddd")
            x = 50
            for f in kind:
                if f in boxes:
                    patch = page(src).crop(boxes[f])
                    im.paste(patch, (x, top + (124 - patch.height) // 2))
                x += 370 if f == "U" else 475
    for kind, pair in sheets.items():
        for j, im in enumerate(pair):
            im.save(OUT / f"ctx-{kind}-{j}.png")
    save(OUT / "context-boxes.json", coords)


if __name__ == "__main__":
    generate()
