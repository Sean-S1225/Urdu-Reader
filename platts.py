"""Local review sheet for the 1884 scan. No dictionary exports."""
import base64, csv, subprocess
from html import escape
from pathlib import Path
from build import source

# Page 7, PDF 21. Pixels relative to the column top at scale-to 2600.
COLUMNS = {
    "L": (
        110,
        183,
        751,
        [
            (38, 184),
            (175, 229),
            (218, 317),
            (305, 385),
            (373, 454),
            (587, 648),
            (633, 715),
            (705, 757),
            (848, 960),
            (1024, 1114),
            (1098, 1154),
            (1136, 1220),
            (1201, 1267),
            (1245, 1353),
        ],
    ),
    "R": (895, 185, 735, [(94, 211), (196, 302), (285, 349), (334, 402), (383, 520)]),
}


def build():
    pdf = source("platts_scan_1", "platts1.pdf")
    data = Path("raw/platts-pilot.tsv")
    items = list(csv.DictReader(data.open(), delimiter="\t")) if data.exists() else []
    boxes = {
        f"{col}{i:02}": (x, y + a, w, b - a)
        for col, (x, y, w, limits) in COLUMNS.items()
        for i, (a, b) in enumerate(limits, 1)
    }
    if items and [r["id"] for r in items] != list(boxes):
        raise ValueError("Review IDs changed")
    if not items:
        data.write_text(
            "id\turdu\thindi\treading\tpos\texcerpt\n"
            + "".join(k + "\t\t\t\t\t\n" for k in boxes)
        )
        items = list(csv.DictReader(data.open(), delimiter="\t"))
    html = """<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Platts · Page 7</title>
<style>body{margin:3% auto;padding:0 4%;max-width:1260px;background:#faf7f0;color:#172f39;font:17px/1.5 system-ui}h1,h2{font-family:Georgia,serif}h2{margin:.2em 0;font-size:26px}bdi{font-weight:400;margin-right:1em}article{background:white;display:grid;grid-template-columns:3fr 2fr;align-items:center;gap:1em;padding:1em;border-bottom:1px solid #d6cfc0}img{width:100%}small,a{color:#805024}input{font:inherit;padding:.6em;width:min(85%,32em)}header{margin:1em 0} @media(max-width:800px){article{display:block}}</style>
<header><small>HISTORICAL REVIEW　 /　 1884　 /　 PRINTED PAGE 7</small><h1>Platts · Transcription pilot</h1>
<p>John T. Platts, <a href="https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884">A Dictionary of Urdū, Classical Hindī, and English</a>. Google scan, part 1, PDF page 21. L and R identify the columns.</p>
<p>AI-assisted drafts pending human review. Compare each selected English excerpt and both scripts with the scan. Line breaks and hyphenation are joined. Readings and grammatical labels are working transcriptions. Adjacent lines may appear in the crops. These records are excluded from Lafz and Yomitan.</p>
<input type=search placeholder="Filter by script, reading or excerpt" aria-label="Filter entries"> <output></output></header>"""
    for item in items:
        k, u, h, r, p, g = [
            escape(item[field])
            for field in ("id", "urdu", "hindi", "reading", "pos", "excerpt")
        ]
        x, y, w, height = boxes[k]
        png = subprocess.check_output(
            [
                "pdftoppm",
                "-scale-to",
                "2600",
                "-f",
                "21",
                "-l",
                "21",
                "-singlefile",
                "-png",
                "-x",
                str(x),
                "-y",
                str(y),
                "-W",
                str(w),
                "-H",
                str(height),
                str(pdf),
            ]
        )
        if not png.startswith(b"\x89PNG"):
            raise ValueError(k)
        img = base64.b64encode(png).decode()
        html += f'<article id="{k}"><img alt="Scan {k}" src="data:image/png;base64,{img}"><div><small>{k} · {p}</small><h2><bdi lang=ur dir=rtl>{u}</bdi><bdi lang=hi>{h}</bdi></h2><i>{r}</i><br>{g}</div></article>'
    html += """<script>const input=document.querySelector('input');input.oninput=()=>{let n=0;for(const el of document.querySelectorAll('article')){const show=el.textContent.toLowerCase().includes(input.value.toLowerCase().trim());el.style.display=show?'':'none';if(show)n++}document.querySelector('output').textContent=n+' records'};input.oninput()</script></html>"""
    Path("artifacts").mkdir(exist_ok=True)
    Path("artifacts/Platts.html").write_text(html)


if __name__ == "__main__":
    build()
