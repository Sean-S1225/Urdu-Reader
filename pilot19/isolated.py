"""Post-hoc oracle Urdu crop diagnostic. No other script or context is shown."""
import sys, random
from score import read, exact, key
from sample import OUT, save, Image, ImageDraw, ImageFont
from PIL import ImageOps, ImageFilter

# Horizontal bounds measured in anonymous columns. Vertical anchors from A.
LIMITS = {
    "t1": [(575, 810), (575, 810), (580, 778)],
    "t2": [(49, 288), (48, 280)],
    "t3": [(59, 254), (60, 342)],
    "t4": [(610, 951), (610, 860)],
    "t5": [(62, 157), (60, 233), (118, 327)],
    "t6": [(572, 837), (572, 875), (570, 780), (570, 841)],
    "t7": [(630, 843), (630, 850), (630, 852), (628, 762)],
    "v1": [(510, 688), (510, 690)],
    "v4": [(420, 683), (405, 575), (400, 507)],
    "v5": [(78, 275), (78, 338), (82, 346), (82, 261)],
    "v6": [(195, 301), (195, 307)],
    "v7": [(598, 836), (598, 852), (598, 835), (598, 827)],
    "v8": [(39, 256), (50, 320)],
}


def generate():
    data = []
    for k, boxes in LIMITS.items():
        name = "recovered" if k == "v4" else k
        m = read(name)
        x, _, _, _ = m["box"]
        refs = read(("test" if k[0] == "t" else "validation") + "-predictions")["A"][k]
        assert len(refs) == len(boxes)
        for i, (l, r) in enumerate(boxes):
            y = m["y"] + refs[i][0]
            data.append((name, k, i, [x + l, y - 57, x + r, y + 55]))
    random.Random(1884).shuffle(data)
    sheet = Image.new("RGB", (864, 19 * 132), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", 21)
    coords = {}
    for n, (name, k, i, rect) in enumerate(data):
        im = Image.open(OUT / (name + ".png")).crop(rect)
        u, v = n // 19 * 432, n % 19 * 132
        draw.text((u + 7, v + 46), str(n + 1), "#06476f", font=font)
        draw.line((u, v + 131, u + 430, v + 131), "#ddd")
        sheet.paste(im, (u + 55, v + 10))
        coords[str(n + 1)] = dict(region=k, index=i, boxes=dict(ur=rect))
        im.save(OUT / f"{n+1}-ur.png")
        for style, pic in [
            ("thin", im.filter(ImageFilter.MaxFilter(3))),
            ("plain", im),
        ]:
            ImageOps.expand(pic, 14, 255).save(OUT / f"{n+1}-ur-{style}.png")
    sheet.save(OUT / "shuffle.png")
    save(OUT / "u-boxes.json", coords)


def score():
    ids = read("u-boxes")
    refs = {r: {} for r in "AB"}
    for n, row in ids.items():
        k = row["region"]
        runs = read(("test" if k[0] == "t" else "validation") + "-predictions")
        for r in refs:
            refs[r][n] = runs[r][k][row["index"]][2]
    systems = {r: read("shuffle" + r) for r in "EF"}
    for kind in ["plain", "thin"]:
        systems["tess-" + kind] = {
            n: read("u-tess")[f"{n}-ur-{kind}"][0].strip() for n in ids
        }
        systems["paddle-" + kind] = {
            n: read("u-paddle")[f"{n}-ur-arabic-{kind}"][0][0][::-1] for n in ids
        }
    for r, labels in refs.items():
        for name, sysout in systems.items():
            assert set(sysout) == set(labels)
            print(
                r,
                name,
                sum(exact(s, sysout[n]) for n, s in labels.items()),
                sum(key(s, "ur") == key(sysout[n], "ur") for n, s in labels.items()),
                sum("�" in s for s in sysout.values()),
            )
    for n in ids:
        if not exact(systems["E"][n], refs["A"][n]) or not exact(
            systems["F"][n], refs["A"][n]
        ):
            print(
                n,
                ids[n]["region"],
                refs["A"][n],
                refs["B"][n],
                systems["E"][n],
                systems["F"][n],
            )


if __name__ == "__main__":
    if sys.argv[1] == "cut":
        generate()
    else:
        score()
