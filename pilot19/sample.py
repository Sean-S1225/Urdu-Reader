"""Bounded image-only Platts experiment. Run from repository root."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import hashlib, json, subprocess, tempfile, time, sys
import numpy as np
from scipy.ndimage import uniform_filter1d

OUT = Path("reports/p19")
SEED = "lafz-native-1884-v1"
LIMIT = 440
PDF = {v: Path(f"raw/platts{v}.pdf") for v in (1, 2)}


def sha(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(p, data):
    s = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if p.exists() and p.read_text() != s:
        raise ValueError(f"Refusing to change {p}")
    p.write_text(s)


def plan(extension=False, cross=False):
    old = {(1, 21)} | {(v, p) for v in PDF for p in range(30, 625, 40)}
    for file in ["m13/boxes.json", "m17/fresh.json"]:
        a = json.loads((OUT.parent / file).read_text())
        old.update((v, p) for v, p, *_ in (a.values() if isinstance(a, dict) else a))
    rows = {}
    for v in PDF:
        for half, start in enumerate((40, 320)):
            pages = sorted(
                range(start, start + 280),
                key=lambda p: hashlib.sha256(f"{SEED}/{v}/{p}".encode()).digest(),
            )
            for i in range(7 if cross else 5 if extension else 3):
                p = next(
                    p
                    for p in pages
                    if all(
                        (v, p + d) not in old
                        and (v, p + d) not in [(r["v"], r["p"]) for r in rows.values()]
                        for d in range(-2, 3)
                    )
                )
                k = (v - 1) * 2 + half
                name = ("d" if i == 0 else "t") + str(k + 1 + 4 * max(i - 1, 0))
                if i >= 3:
                    name = "v" + str(k + 1 + 4 * (i - 3))
                if i >= 5:
                    name = "x" + str(k + 1 + 4 * (i - 5))
                rows[name] = dict(
                    v=v,
                    p=p,
                    side="LR"[(half + i + v) % 2],
                    y=[1400, 2400, 3400, 1920][(i + k) % 4],
                )
    return dict(
        seed=SEED,
        excluded=sorted(old),
        pdf={v: sha(p) for v, p in PDF.items()},
        height=LIMIT,
        rows=dict(sorted(rows.items())),
    )


def native(v, p):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(
            ["pdfimages", "-f", str(p), "-l", str(p), "-png", str(PDF[v]), d + "/page"],
            check=True,
        )
        im = Image.open(d + "/page-000.png").convert("L")
        assert im.height > 5000 and im.width > 3100
        return im


def column(im, side):
    w, h = im.size
    a = np.asarray(im)[500 : h - 500, :] < 128
    n = uniform_filter1d(a.sum(axis=0).astype(float), 116)
    l, r = int(w * 0.39), int(w * 0.61)
    gutter = l + int(n[l:r].argmin())
    return (0, gutter + 36) if side == "L" else (gutter - 36, w)


def prepare(split):
    OUT.mkdir(exist_ok=True, parents=True)
    extension = split in ("v", "plan-v", "recover")
    cross = split in ("x", "plan-x")
    cfg = plan(extension, cross)
    path = OUT / (
        "plan-x.json" if cross else "plan-v.json" if extension else "plan.json"
    )
    save(path, cfg)
    print(sha(path), cfg["rows"], flush=True)
    if split.startswith("plan"):
        return
    assert split in ("d", "t", "v", "recover", "x")
    for name, row in cfg["rows"].items():
        if name != "v4" if split == "recover" else name[0] != split:
            continue
        start = time.monotonic()
        im = native(row["v"], row["p"])
        if split == "recover" or (cross and np.mean(np.asarray(im) < 128) < 0.01):
            if split == "recover":
                assert im.getextrema() == (255, 255)
                name = "recovered"
            with tempfile.TemporaryDirectory() as d:
                p = str(row["p"])
                subprocess.run(
                    [
                        "pdftoppm",
                        "-f",
                        p,
                        "-l",
                        p,
                        "-scale-to-x",
                        str(im.width),
                        "-scale-to-y",
                        str(im.height),
                        "-singlefile",
                        "-gray",
                        str(PDF[row["v"]]),
                        d + "/render",
                    ],
                    check=True,
                )
                im = Image.open(d + "/render.pgm").convert("L")
                assert im.getextrema()[0] < 100
        x, r = column(im, row["side"])
        y = row["y"]
        area = (x, y - 170, r, min(im.height, y + 2100))
        im.save(OUT / (name + ".png"))
        col = im.crop(area)
        sheet = Image.new("RGB", (col.width + 85, col.height), "white")
        sheet.paste(col, (85, 0))
        draw = ImageDraw.Draw(sheet)
        font = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", 20)
        for u in range(-150, col.height - 170, 50):
            draw.text((0, u + 158), str(u), "#245792", font=font)
            draw.line((58, u + 170, 84, u + 170), "#245792", 2)
        for u in (0, LIMIT):
            draw.line((0, u + 170, 84, u + 170), "red", 4)
            draw.line((sheet.width - 12, u + 170, sheet.width, u + 170), "red", 4)
        sheet.crop((0, 0, sheet.width, 1120)).save(OUT / (name + "a.png"))
        sheet.crop((0, 1020, sheet.width, sheet.height)).save(OUT / (name + "b.png"))
        save(
            OUT / (name + ".json"),
            dict(
                **row,
                box=area,
                size=im.size,
                hashes=[
                    sha(OUT / (name + suffix + ".png")) for suffix in ("", "a", "b")
                ],
            ),
        )
        print(name, area, im.size, round(time.monotonic() - start, 3), flush=True)


if __name__ == "__main__":
    prepare(sys.argv[1])
