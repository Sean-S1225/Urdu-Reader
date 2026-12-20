"""Best contiguous excerpt match in mixed-script OCR against provisional drafts."""
import csv, json, re, unicodedata
from pathlib import Path
from collections import Counter
from frequency import norm
from platts15 import augment

OUT = Path("reports/m16")


def distance(ref, text):
    # Edit distance with free surrounding text. Scan crops contain adjacent lines.
    prior = [0] * (len(text) + 1)
    for i, a in enumerate(ref, 1):
        row = [i]
        for j, b in enumerate(text, 1):
            row.append(min(prior[j] + 1, row[-1] + 1, prior[j - 1] + (a != b)))
        prior = row
    return min(prior)


def letters(s):
    return re.sub("[^a-z]", "", unicodedata.normalize("NFKD", s.lower()))


def ur(s):
    return " ".join(
        re.findall(r"[\u0621-\u063a\u0641-\u064a\u066e-\u06d3]+", norm("ur", s))
    )


def benchmark():
    refs = augment([])
    assert len(refs) == 40
    systems = {
        name: json.loads((OUT / (name + ".json")).read_text())
        for name in ["eng+urd", "urd+eng"]
    }
    path = OUT / "vision.tsv"
    if path.exists() and len(path.read_text().splitlines()) == 41:
        systems["vision"] = dict(
            line.split("\t", 1) for line in path.read_text().splitlines()[1:]
        )
    with (OUT / "benchmark.tsv").open("w") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow(
            ["engine", "crop", "headword found", "English edits", "English letters"]
        )
        for engine, rows in systems.items():
            total = Counter()
            assert set(rows) == {r[5] for r in refs}
            for head, _, _, _, _, i, _, gloss in refs:
                text = rows[i]
                hit = " " + ur(head) + " " in " " + ur(text) + " "
                target = letters(gloss)
                edits = distance(target, letters(text))
                total.update(
                    heads=int(hit),
                    exact=int(edits == 0),
                    edits=edits,
                    letters=len(target),
                )
                out.writerow([engine, i, int(hit), edits, len(target)])
            print(engine, total, round(total["edits"] / total["letters"] * 100, 2))


if __name__ == "__main__":
    assert distance("cat", "thecator") == 0 and distance("cat", "cot") == 1
    benchmark()
