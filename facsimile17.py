"""Build a private scan finder from the text layer and page coordinates in both PDFs."""
import base64, csv, gzip, hashlib, html, json, re, subprocess
from pathlib import Path
from platts17 import OUT, ROOT
from build import source
from platts15 import augment


def lines():
    pages = []
    for vol, n in [(1, 642), (2, 662)]:
        pdf = source(f"platts_scan_{vol}", f"platts{vol}.pdf")
        xhtml = OUT / f"vol{vol}.xhtml"
        if not xhtml.exists():
            subprocess.run(
                ["pdftotext", "-bbox-layout", str(pdf), str(xhtml)], check=True
            )
        matches = re.finditer(
            r'<page width="([.0-9]+)" height="([.0-9]+)">(.*?)</page>',
            xhtml.read_text(),
            re.S,
        )
        count = 0
        for count, m in enumerate(matches, 1):
            width, height = float(m[1]), float(m[2])
            rows = []
            for row in re.finditer(
                r'<line xMin="([-.0-9]+)" yMin="([-.0-9]+)" xMax="([-.0-9]+)" yMax="([-.0-9]+)">(.*?)</line>',
                m[3],
                re.S,
            ):
                words = re.findall(r"<word [^>]*>(.*?)</word>", row[5])
                text = html.unescape(" ".join(words)).strip()
                if text:
                    coords = [
                        round(float(row[k]) * 1000 / (width if k % 2 else height))
                        for k in range(1, 5)
                    ]
                    rows.append([text, *coords])
            pages.append([vol, count, rows])
        assert count == n, count
    return pages


def assemble():
    pages = lines()
    heads = {}
    boxes = json.loads((ROOT / "boxes.json").read_text())
    for i, w in csv.reader(open("raw/platts-heads.tsv"), delimiter="\t"):
        heads[i] = [w, "", *boxes[int(i) - 1][:4]]
    review = augment([])
    for w, _, _, _, _, i, _, g in review:
        heads[i] = [w, g, *boxes[int(i) - 1][:4]]
    fresh = json.loads((OUT / "fresh.json").read_text())
    ocr = json.loads((OUT / "head.json").read_text())
    body = json.loads((OUT / "body.json").read_text())
    for i, w, g in csv.reader(open("raw/platts17.tsv"), delimiter="\t"):
        vol, page, x, y, _ = fresh[i]
        heads[i] = [w, g, vol, page, x, y]
        encoded = base64.b64encode((OUT / f"fresh/{i}.png").read_bytes()).decode()
        review.append([w, "", "", str(vol), str(page), i, encoded, g])
    assert len(heads) == 566 and len(review) == 88
    for item in review:
        item[2] = ocr[item[5]] + "\n" + body[item[5]]
    reviewpage = (
        Path("site/transcribe.html")
        .read_text()
        .replace(
            "DATA_HERE", json.dumps(review, ensure_ascii=False).replace("<", r"\u003c")
        )
    )
    Path("artifacts/community/Platts-review-17.html").write_text(reviewpage)
    print(
        "pages",
        len(pages),
        "with OCR",
        sum(bool(p[2]) for p in pages),
        "lines",
        sum(len(p[2]) for p in pages),
    )
    data = json.dumps(
        [pages, heads], ensure_ascii=False, separators=(",", ":")
    ).encode()
    encoded = base64.b64encode(gzip.compress(data, 4, mtime=0)).decode()
    (OUT / "index.b64").write_text(encoded)


def shell():
    data = (OUT / "index.b64").read_text()
    page = Path("site/facsimile.html").read_text().replace("DATA_HERE", data)
    Path("artifacts/Platts-finder.html").write_text(page)


if __name__ == "__main__":
    import sys

    if "--shell-only" not in sys.argv:
        assemble()
    if Path("site/facsimile.html").exists():
        shell()
