"""Local Platts spelling experiment. No definitions enter the lexicon."""
import hashlib
import csv, json, re, base64, subprocess, html
from functools import lru_cache
from pathlib import Path
from coverage13 import inventory, wikirows
from frequency import REPORT, OUT, news, norm


@lru_cache(1)
def ocr(vol, page):
    raw = subprocess.check_output(
        [
            "pdftotext",
            "-bbox",
            "-f",
            str(page),
            "-l",
            str(page),
            f"raw/platts{vol}.pdf",
            "-",
        ]
    ).decode()
    scale = 2250 / float(re.search(r'<page .*?height="(.*?)"', raw)[1])
    return [
        (float(x) * scale, (float(y) + float(y2)) * scale / 2, html.unescape(w))
        for x, y, y2, w in re.findall(
            r'<word xMin="(.*?)" yMin="(.*?)" xMax=".*?" yMax="(.*?)">(.*?)</word>', raw
        )
    ]


def read_head(vol, page, x, y, right):
    line = sorted(
        (u, w) for u, v, w in ocr(vol, page) if x + 8 <= u < right and abs(v - y) < 16
    )
    letters = []
    for u, w in line:
        if u > x + 160:
            break
        if re.fullmatch("[ء-ۓ]+", w):
            letters.append(w)
        elif letters:
            break
    return "".join(letters[::-1]), " ".join(w for _, w in line)


def build():
    pin = "9f96458175d8edece229b6f1bcfc53febe543961e8a158b00e1ab35ebd61369b"
    if hashlib.sha256((REPORT / "boxes.json").read_bytes()).hexdigest() != pin:
        raise ValueError(
            "Marker coordinates changed. Recheck the local transcriptions against the new crops."
        )
    boxes = json.loads((REPORT / "boxes.json").read_text())
    ends = json.loads((REPORT / "ends.json").read_text())
    context = {
        r["id"]: r
        for r in csv.DictReader(open("lexicon/platts-context.tsv"), delimiter="\t")
    }
    heads = list(csv.reader(open("raw/platts-heads.tsv"), delimiter="\t"))
    assert len(heads) == len(set(i for i, w in heads)) == 500
    a, b, t = inventory("ur")
    c, _, _ = news("ur")
    want = {norm("ur", w) for _, w in heads}
    wiki = {w: (n, d) for w, n, d, r in wikirows("ur") if w in want}
    data = []
    for i, w in heads:
        vol, page, x, y, right = boxes[int(i) - 1]
        guess, line = read_head(vol, page, x, y, right)
        # Group approximate OCR lines until the next marker in this column.
        lines = []
        for u, v, token in sorted(ocr(vol, page), key=lambda t: t[1]):
            if x <= u < right and y - 15 <= v < ends[int(i) - 1] - 12:
                if not lines or v - lines[-1][0] > 13:
                    lines.append((v, []))
                lines[-1][1].append((u, token))
        excerpt = " / ".join(" ".join(w for _, w in sorted(row)) for _, row in lines)
        key = norm("ur", w)
        n, d = wiki.get(key, (0, 0))
        data.append(
            dict(
                id=i,
                part=vol,
                page=page,
                x=x,
                y=y,
                draft=w,
                ocr=guess,
                agree=key == norm("ur", guess),
                wiki=n,
                articles=d,
                news=c[key],
                reader=(key in a or key in b),
                tables=key in t,
                line=line,
                excerpt=excerpt,
            )
        )
    for r in data:
        r["candidate"] = (
            not (r["reader"] or r["tables"]) and r["articles"] >= 5 and r["news"] >= 1
        )
        review = context.pop(r["id"], {})
        if bool(review) != r["candidate"] or review and review["draft"] != r["draft"]:
            raise ValueError(r["id"])
        r["review"] = review.get("review", "")
        r["note"] = review.get("note", "")
    if context:
        raise ValueError(context)
    with (REPORT / "platts.tsv").open("w") as f:
        writer = csv.DictWriter(f, data[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(data)
    for field in ["ocr", "agree", "wiki", "news", "reader", "tables", "candidate"]:
        print(field, sum(bool(r[field]) for r in data))
    print(
        "distinct",
        len(want),
        "both",
        sum(bool(r["news"] and r["wiki"]) for r in data),
        "union",
        sum(r["reader"] or r["tables"] for r in data),
        "5 articles",
        sum(r["articles"] >= 5 for r in data),
        "pages",
        len(set((r["part"], r["page"]) for r in data)),
    )
    print([r["draft"] for r in data if r["candidate"]])
    for r in data:
        r["img"] = base64.b64encode(
            (REPORT / ("entry-" + r["id"] + ".png")).read_bytes()
        ).decode()
    template = Path("site/platts13.html").read_text()
    (OUT / "community/Platts-500.html").write_text(
        template.replace(
            "DATA_HERE", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
        )
    )


if __name__ == "__main__":
    build()
