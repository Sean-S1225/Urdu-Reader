"""New Platts pages, fixed before OCR. Keep crop IDs stable for transcription."""
from sample13 import scan
from pathlib import Path
import json
from PIL import Image, ImageDraw
from platts17 import OUT


def build():
    boxes = {}
    directory = OUT / "fresh"
    directory.mkdir(parents=True, exist_ok=True)
    for vol, page in [
        (1, 95),
        (1, 252),
        (1, 403),
        (1, 513),
        (2, 90),
        (2, 257),
        (2, 405),
        (2, 540),
    ]:
        rows = list(scan(f"raw/platts{vol}.pdf", page))
        chosen = []
        for im, (x, y, r) in rows:
            if y < 210 or any(abs(x - a) < 100 and abs(y - b) < 52 for a, b in chosen):
                continue
            chosen.append((x, y))
            i = str(1000 + len(boxes))
            boxes[i] = [vol, page, x, y, r]
            im.crop((x - 4, y - 30, r, y + 76)).save(directory / f"{i}.png")
            if len(chosen) == 6:
                break
    (OUT / "fresh.json").write_text(json.dumps(boxes))
    for n in range(0, len(boxes), 12):
        sheet = Image.new("L", (656, 110 * min(12, len(boxes) - n)), 255)
        for j, i in enumerate(list(boxes)[n : n + 12]):
            ImageDraw.Draw(sheet).text((0, j * 110 + 22), i, fill=0)
            sheet.paste(Image.open(directory / f"{i}.png"), (45, j * 110))
        sheet.save(OUT / f"sheet{n}.png")
    print(len(boxes))


if __name__ == "__main__":
    build()
