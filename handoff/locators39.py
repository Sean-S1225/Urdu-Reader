"""Compare proposed image indexes to local Archive scan metadata. No rights decisions."""
from pathlib import Path
from collections import Counter
import csv, re, json, xml.etree.ElementTree as ET
from check36 import LIVE, require, text

root = Path("reports/m39")


def check(title):
    key = f"u37-{title}-edition"
    run = json.loads(text(LIVE / "tasks.json"))[key]["run"]
    require(re.fullmatch(key + "-[a-f0-9]{12}", run), "run ID")
    rows = list(
        csv.DictReader(
            text(LIVE / "reports" / run / "pages.tsv").splitlines(), delimiter="\t"
        )
    )
    require(len(rows) == 20, "count")
    counts = Counter()
    for row in rows:
        v = int(row["volume"])
        item = (
            f"farhangiafiyah0{v}amaduoft"
            if title == "asifiya"
            else f"noorullughat-v{v}"
        )
        match = re.fullmatch(
            "https://archive[.]org/details/" + item + "/page/n([0-9]+)/mode/1up",
            row["url"],
        )
        require(match and 1 <= v <= 4, "item")
        metadata = json.loads(text(root / (item + ".json")))["result"]
        tree = ET.fromstring(text(root / (item + ".xml")))
        require(
            tree.findtext("bookData/bookId") == item == metadata["identifier"],
            "item ID",
        )
        pages = [
            p
            for p in tree.findall("pageData/page")
            if p.findtext("addToAccessFormats") != "false"
        ]
        page = pages[int(match[1])]
        label = page.findtext("pageNumber")
        counts[
            "unlabeled"
            if not label
            else "same"
            if label == row["printed_page"]
            else "different"
        ] += 1
    print(title, counts)


if __name__ == "__main__":
    for title in ["asifiya", "noor"]:
        check(title)
