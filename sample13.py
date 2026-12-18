"""Find column start markers on a systematic sample of the two Platts scans."""
from pathlib import Path
import subprocess, io, json
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw
from build import source

OUT = Path("reports/m13")


def scan(pdf, page):
    buf = subprocess.check_output(
        [
            "pdftoppm",
            "-gray",
            "-scale-to",
            "2250",
            "-f",
            str(page),
            "-l",
            str(page),
            "-singlefile",
            pdf,
        ]
    )
    im = Image.open(io.BytesIO(buf))
    a = np.asarray(im) < 125
    h, w = a.shape
    # Full-height rule near the gutter
    gutter = int(0.41 * w) + a[:, int(0.41 * w) : int(0.63 * w)].sum(axis=0).argmax()
    for left, right in [(0, gutter), (gutter, w)]:
        half = a[:, left + 6 : right - 6]
        labels, n = ndimage.label(half, np.ones((3, 3)))
        marks = []
        for y, x in ndimage.find_objects(labels):
            if (
                7 <= x.stop - x.start <= 18
                and 7 <= y.stop - y.start <= 18
                and 180 < y.start < 2050
                and x.start < half.shape[1] * 0.52
                and half[y, x].mean() > 0.39
            ):
                if half[y.start : y.stop, max(0, x.start - 15) : x.start].any():
                    continue
                marks.append((x.start, (y.start + y.stop) // 2))
        if not marks:
            continue
        centers = [(sum(abs(x - z) < 16 for z, _ in marks), x) for x, _ in marks]
        count, center = max(
            centers, key=lambda pair: min(8, pair[0]) * 3 - pair[1] * 0.4
        )
        for x, y in marks:
            if abs(x - center) > 19:
                continue
            x += left + 6
            yield im, (x, y, min(w, x + 600))


def run():
    OUT.mkdir(exist_ok=True, parents=True)
    items = []
    ends = []
    for vol in [1, 2]:
        pdf = source(f"platts_scan_{vol}", f"platts{vol}.pdf")
        for page in range(30, 625, 40):
            rows = list(scan(pdf, page))
            print(vol, page, len(rows), flush=True)
            if len(rows) < 6:
                continue
            for idx in np.linspace(0, len(rows) - 1, min(len(rows), 22), dtype=int):
                im, (x, y, right) = rows[idx]
                items.append([vol, page, x, y, right])
                # Stop before the next detected marker in this column. A missing
                # marker can merge entries, so the context always stays unverified.
                end = min(
                    [ny for _, (nx, ny, _) in rows if abs(nx - x) < 75 and ny > y + 17]
                    or [2075]
                )
                ends.append(end)
                im.crop((x - 4, y - 30, right, end - 9)).save(
                    OUT / f"entry-{len(items)}.png"
                )
                im.crop((x - 4, y - 37, right, y + 74)).save(OUT / f"{len(items)}.png")
    (OUT / "boxes.json").write_text(json.dumps(items, default=int))
    (OUT / "ends.json").write_text(json.dumps(ends, default=int))
    for start in range(0, len(items), 60):
        sheet = Image.new("L", (801, 800), 255)
        draw = ImageDraw.Draw(sheet)
        for i in range(start, min(start + 60, len(items))):
            u, v = (i % 60) // 20 * 267, i % 20 * 40
            crop = Image.open(OUT / f"{i+1}.png")
            sheet.paste(crop.crop((0, 9, 308, 61)).resize((235, 39)), (u + 32, v))
            draw.text((u, v + 14), str(i + 1), fill=0)
        sheet.save(OUT / f"s{start}.png")


if __name__ == "__main__":
    run()
