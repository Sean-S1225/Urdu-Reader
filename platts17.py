"""Isolate a header strip from each M13 crop without looking at its transcription."""
from pathlib import Path
import csv, json
import numpy as np
from PIL import Image, ImageOps, ImageFilter

OUT = Path("reports/m17")
ROOT = Path("reports/m13")


def strip(img):
    # Origin markers are generally 10-15 px wide and vertically centered at 30.
    # Use a gap between scripts, keeping small spaces inside Arabic words.
    region = img.crop((21, 5, min(img.width, 235), min(50, img.height)))
    arr = np.asarray(region)
    dark = arr < 140
    columns = dark[4:33].sum(axis=0) > 0
    spans = np.where(np.diff(np.r_[False, ~columns, False]))[0].reshape(-1, 2)
    end = next((int(i) for i, j in spans if i >= 29 and j - i >= 9), 140)
    patch = region.crop((0, 0, end, region.height))
    return ImageOps.expand(
        patch.resize((patch.width * 2, patch.height * 2), Image.Resampling.LANCZOS),
        border=14,
        fill=255,
    )


def thin(img):
    enlarged = img.resize((img.width * 2, img.height * 2), Image.Resampling.LANCZOS)
    return ImageOps.expand(
        enlarged.filter(ImageFilter.MaxFilter(3)), border=18, fill=255
    )


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    ids = dict(csv.reader(open("raw/platts-heads.tsv"), delimiter="\t"))
    extras = [row[0] for row in csv.reader(open("raw/platts15.tsv"), delimiter="\t")]
    order = list(dict.fromkeys(extras + list(ids)))
    for name in ("head", "thin", "body"):
        (OUT / name).mkdir(exist_ok=True)
    for i in order:
        im = Image.open(ROOT / f"entry-{i}.png").convert("L")
        head = strip(im)
        head.save(OUT / f"head/{i}.png")
        head.filter(ImageFilter.MaxFilter(3)).save(OUT / f"thin/{i}.png")
        if i in extras:
            thin(im.crop((0, 0, im.width, min(260, im.height)))).save(
                OUT / f"body/{i}.png"
            )
    (OUT / "order.json").write_text(json.dumps(order))


def prepare_extra():
    ids = json.loads((OUT / "order.json").read_text())
    fresh = json.loads((OUT / "fresh.json").read_text())
    (OUT / "aligned").mkdir(exist_ok=True)
    for i in ids + list(fresh):
        im = Image.open(
            OUT / f"fresh/{i}.png" if i in fresh else ROOT / f"entry-{i}.png"
        ).convert("L")
        if i in fresh:
            strip(im).save(OUT / f"head/{i}.png")
            thin(im).save(OUT / f"body/{i}.png")
        # A minority of markers are offset by a noisy gutter. Pick the
        # first compact component near the expected marker baseline.
        from scipy import ndimage

        labels, n = ndimage.label(
            np.asarray(im.crop((0, 18, 100, 42))) < 130, np.ones((3, 3))
        )
        start = 21
        for y, x in sorted(ndimage.find_objects(labels), key=lambda obj: obj[1].start):
            if (
                7 <= y.stop - y.start <= 18
                and 7 <= x.stop - x.start <= 19
                and abs((y.start + y.stop) / 2 - 12) < 4
            ):
                start = x.stop + 2
                break
        band = im.crop((start, 6, start + 197, min(48, im.height)))
        dark = np.asarray(band) < 140
        cols = dark[6:33].sum(axis=0) > 0
        gaps = np.where(np.diff(np.r_[False, ~cols, False]))[0].reshape(-1, 2)
        end = next((int(i) for i, j in gaps if i >= 25 and j - i >= 7), 128)
        patch = band.crop((0, 0, end, band.height))
        patch = patch.resize(
            (patch.width * 3, patch.height * 3), Image.Resampling.LANCZOS
        )
        ImageOps.expand(patch, border=22, fill=255).save(OUT / f"aligned/{i}.png")


if __name__ == "__main__":
    build()
    prepare_extra()
