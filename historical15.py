"""Screen archival text locally. Script identification cannot measure OCR accuracy."""
from collections import Counter
from pathlib import Path
from urllib.parse import quote
import csv
from frequency import norm, TOKEN
from coverage13 import wikirows
from build import source, sources

PINS = [
    "ef4634b8483d9af6e52098f3af296247977adc7c437069f47b0d3876f3258787",
    "219588c72a5e9645c6c26c3325a06c483c1c128dccd67c8b19e87143c1f04302",
    "c91132e020e65055b36178bbd92276221932ad9d9100b62055a467c3ea0a3aa4",
    "4d60a7a0258f78faf50e8fd13a0ace021b3f954efef16106ba09594a4de5d388",
    "339513e17114215b5cea0adaab477693e83756dc31ed59a8f2c5b7da0d854455",
]


def build():
    known = {w for w, c, d, r in wikirows("ur") if d >= 5 and r <= 100000}
    out = Path("reports/m15")
    out.mkdir(parents=True, exist_ok=True)
    with (out / "historical.tsv").open("w") as f:
        wr = csv.writer(f, delimiter="\t")
        wr.writerow(
            [
                "edition",
                "tokens",
                "in vocabulary %",
                "single letter %",
                "3+ letters in vocabulary %",
            ]
        )
        for i, pin in enumerate(PINS, 1):
            group = "FarhangAsifiya" if i < 5 else "NoorulLughatwithContents"
            name = (
                f"0051{i}_Farhang_Asifiya_{i}_djvu.txt"
                if i < 5
                else "Noorul Lughat (with contents)_djvu.txt"
            )
            sources[name] = dict(
                version=pin,
                url="https://archive.org/download/" + group + "/" + quote(name),
            )
            raw = source(name, "m15/" + name).read_text()
            counts = Counter(norm("ur", w) for w in TOKEN["ur"].findall(raw))

            def share(pred, minimum=1):
                n = sum(c for w, c in counts.items() if len(w) >= minimum)
                return round(
                    100
                    * sum(c for w, c in counts.items() if len(w) >= minimum and pred(w))
                    / n,
                    2,
                )

            wr.writerow(
                [
                    name,
                    counts.total(),
                    share(known.__contains__),
                    share(lambda w: len(w) == 1),
                    share(known.__contains__, 3),
                ]
            )
    print((out / "historical.tsv").read_text())


if __name__ == "__main__":
    build()
