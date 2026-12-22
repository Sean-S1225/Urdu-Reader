"""Prepare image-only Platts packets in the primary checkout, outside the worker."""
from pathlib import Path
import hashlib, json, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

P = Path("reports/p19")
OUT = Path("reports/m36/scans")


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def page(v, p):
    with tempfile.TemporaryDirectory() as tmp:
        dest = tmp + "/page"
        pdf = f"raw/platts{v}.pdf"
        subprocess.run(
            ["pdfimages", "-f", str(p), "-l", str(p), "-png", pdf, dest], check=True
        )
        img = Image.open(dest + "-000.png").convert("L")
        if img.height < 5000 or np.mean(np.asarray(img) < 128) < 0.01:
            subprocess.run(
                [
                    "pdftoppm",
                    "-f",
                    str(p),
                    "-l",
                    str(p),
                    "-singlefile",
                    "-gray",
                    "-scale-to",
                    "5800",
                    pdf,
                    dest,
                ],
                check=True,
            )
            img = Image.open(dest + ".pgm").convert("L")
        if img.height < 5000 or np.mean(np.asarray(img) < 128) < 0.01:
            raise ValueError((v, p, "unusable"))
        return img


def render(img, ident):
    w, h = img.size
    ink = (np.asarray(img)[500:-500] < 128).sum(axis=0)
    density = np.convolve(ink, np.ones(116), mode="same")
    lo = int(w * 0.39)
    mid = lo + int(density[lo : int(w * 0.61)].argmin())
    font = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", 22)
    for side, (left, right) in zip("LR", [(0, mid + 60), (mid - 60, w)]):
        prefix = ident + side
        regions = []
        for y in range(0, h, 1100):
            bottom = min(y + 1350, h)
            if y and h - y <= 250:
                break
            sheet = Image.new("RGB", (right - left + 95, bottom - y), "white")
            sheet.paste(img.crop((left, y, right, bottom)), (95, 0))
            pen = ImageDraw.Draw(sheet)
            for j in range(y, bottom, 50):
                pen.text((3, j - y - 11), str(j), "#245792", font=font)
                pen.line((63, j - y, 93, j - y), "#245792", 2)
            name = f"{prefix}-{y:04d}.png"
            sheet.save(OUT / name)
            regions.append([name, left, y, right, bottom, digest(OUT / name)])
        yield prefix, regions


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plan = json.loads((P / "plan-x.json").read_text())
    used = set(map(tuple, plan["excluded"])) | {
        (r["v"], r["p"]) for r in plan["rows"].values()
    }
    inventory = {}
    for v in (1, 2):
        if digest(Path(f"raw/platts{v}.pdf")) != plan["pdf"][str(v)]:
            raise ValueError("PDF changed")
        for i, base in enumerate([105, 285, 485]):
            start = next(
                p
                for p in range(base, base + 75)
                if all((v, j) not in used for j in range(p - 2, p + 6))
            )
            for p in range(start, start + 4):
                ident = f"p{v}-{p}"
                print(ident, flush=True)
                for key, regions in render(page(v, p), ident):
                    inventory[key] = dict(volume=v, page=p, side=key[-1], tiles=regions)
    (OUT.parent / "pages.json").write_text(json.dumps(inventory, indent=2))


if __name__ == "__main__":
    main()
