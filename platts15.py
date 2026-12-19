"""Bind a second transcription pass to exact M13 crops. No correction by OCR."""
import csv, hashlib, json, base64
from pathlib import Path

ROOT = Path("reports/m13")


def augment(drafts):
    tsv = Path("raw/platts15.tsv")
    if not tsv.exists():
        return []
    if (
        hashlib.sha256(tsv.read_bytes()).hexdigest()
        != "1f84a728c52f3a30dede544e2fc377a3730ec70e1012d2145a772a4e27349a35"
    ):
        raise ValueError(
            "Review the private transcription revision before changing its pin."
        )
    by_id = {r[5]: r for r in drafts}
    boxes = json.loads((ROOT / "boxes.json").read_text())
    images = hashlib.sha256()
    review = []
    with tsv.open() as f:
        for i, w, g in csv.reader(f, delimiter="\t"):
            img = (ROOT / f"entry-{i}.png").read_bytes()
            images.update(img)
            part, page, *_ = boxes[int(i) - 1]
            encoded = base64.b64encode(img).decode()
            if i in by_id:
                row = by_id[i]
                if row[0] != w or row[6] != encoded:
                    raise ValueError(i)
                row.append(g)
            else:
                row = [w, "", "", str(part), str(page), i, encoded, g]
                drafts.append(row)
            review.append(row)
    if (
        len({r[5] for r in review}) != 40
        or images.hexdigest()
        != "25870ef1ef30f57643b7ee51f65b2969d3ac6d88ae26a9fe57a83e1074830171"
    ):
        raise ValueError("Crop mismatch. Recheck against the page.")
    return review


if __name__ == "__main__":
    with (ROOT / "platts.tsv").open() as f:
        drafts = [
            [
                r["draft"],
                "",
                r["excerpt"],
                r["part"],
                r["page"],
                r["id"],
                base64.b64encode(
                    (ROOT / ("entry-" + r["id"] + ".png")).read_bytes()
                ).decode(),
            ]
            for r in csv.DictReader(f, delimiter="\t")
        ]
    review = augment(drafts)
    print(len(review), "draft excerpts,", len(drafts), "sample records")
    html = (
        Path("site/transcribe.html")
        .read_text()
        .replace(
            "DATA_HERE", json.dumps(review, ensure_ascii=False).replace("<", r"\u003c")
        )
    )
    Path("artifacts/community/Platts-review.html").write_text(html)
