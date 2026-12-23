"""Read-only verification of queued research. Run in the primary checkout."""
import csv, hashlib, json, re, subprocess
from collections import Counter
from pathlib import Path
from check36 import LIVE, check, require, text, file

ROOT = Path("reports/m37")


def tab(path, columns, expected):
    rows = list(csv.reader(text(path).splitlines(), delimiter="\t"))
    require(
        len(rows) == expected + 1 and all(len(r) == columns for r in rows), path.name
    )
    return rows[1:]


def review(run, name, pages):
    require(run.is_dir() and not run.is_symlink(), "unsafe report path")
    text(run / "REPORT.md")
    if name.startswith(("p37-full-", "p37-heads-", "p37-repeat-")):
        k = name.split("-", 2)[2].upper()
        k = "p" + k[1:]
        job = dict(
            kind="heads" if "heads-" in name else "full",
            expected={k: pages[k]["tiles"][-1][4]},
        )
        check(run, job)
        require(json.loads(text(run / "result.json"))[k], "inspect empty column")
        return
    allow = {"REPORT.md"}
    if name.startswith("u37-") and name.endswith("-edition"):
        allow.add("pages.tsv")
        rows = tab(run / "pages.tsv", 5, 20)
        title = name.split("-")[1]
        require(
            [r[0] for r in rows]
            in (list(map(str, range(1, 21))), [f"{title}-{i:02}" for i in range(1, 21)])
            and len({r[3] for r in rows}) == 20
            and all(
                r[3].startswith("https://") and all(x.strip() for x in r) for r in rows
            )
            and len({tuple(r[3:]) for r in rows}) == 20,
            "page locators",
        )
    elif name.startswith("u37-") and ("-heads-" in name or "-text-" in name):
        allow.add("result.json")
        rows = json.loads(text(run / "result.json"))
        require(
            isinstance(rows, list)
            and rows
            and all(
                isinstance(r, dict)
                and set(r) == set("column line head grammar body note".split())
                for r in rows
            ),
            "monolingual rows",
        )
    elif name.startswith(("p37-joins-", "p37-bridges-")):
        allow.add("joins.tsv")
        rows = tab(run / "joins.tsv", 6, 4 if "bridges" in name else 3)
        require(len({tuple(r[:2]) for r in rows}) == len(rows), "duplicate boundary")
    elif name in (
        "u37-noor-typography",
        "u37-noor-layout",
        "u37-noor-reprint",
        "u37-noor-license",
    ):
        # Optional supplemental tables inspected in M39. Never execute worker files.
        filename, header, count = {
            "u37-noor-typography": (
                "segments.tsv",
                "images printed_pages content source_seen evidence_images",
                14,
            ),
            "u37-noor-license": (
                "rights-chain.tsv",
                "material who date evidence status",
                7,
            ),
            "u37-noor-layout": (
                "page-gaps.tsv",
                "part image_before printed_before image_after printed_after numbers_absent check",
                9,
            ),
            "u37-noor-reprint": (
                "scans.tsv",
                "item part title_or_record_details images page_rule largest_image_seen state",
                6,
            ),
        }[name]
        if (run / filename).exists():
            allow.add(filename)
            require(
                text(run / filename).splitlines()[0].split("\t") == header.split(),
                "page map header",
            )
            rows = tab(run / filename, len(header.split()), count)
            require(all(all(x.strip() for x in r) for r in rows), "page map")
    elif name.startswith("p37-ocr-source-"):
        # Validate the structure of inspected evidence. Counts do not imply
        # agreement with the model files (see glyph39.py).
        schemas = {
            "0": [("models.tsv", 8, 5), ("characters.tsv", 5, 18)],
            "1": [("models.tsv", 8, 5), ("characters.tsv", 5, 20)],
            "2": [("models.tsv", 8, 3), ("naskh-training-pages.tsv", 3, 7)],
            "3": [("datasets.tsv", 6, 5), ("letters-sample.tsv", 2, 16)],
            "4": [("models.tsv", 7, 4), ("published-scores.tsv", 7, 4)],
        }
        for filename, width, count in schemas[name.split("-")[-1]]:
            if (run / filename).exists():
                allow.add(filename)
                records = tab(run / filename, width, count)
                require(len({r[0] for r in records}) == count, "OCR evidence IDs")
                if filename == "characters.tsv":
                    require(
                        all(
                            len(r[0]) == 1 and r[1] == f"U+{ord(r[0]):04X}"
                            for r in records
                        ),
                        "OCR code points",
                    )
    elif name.startswith("p37-glyph-"):
        allow.add("glyphs.tsv")
        ids = set(range(int(name[-1]) + 1, 38, 4))
        require(
            {int(r[0]) for r in tab(run / "glyphs.tsv", 5, len(ids))} == ids,
            "glyph IDs",
        )
    elif name.startswith("x37-"):
        allow.add("review.tsv")
        tab(run / "review.tsv", 4, len(json.loads(text(ROOT / (name + ".json")))))
    elif name == "p37-ocr-protocol":
        pass
    for f in run.iterdir():
        require(
            f.is_file()
            and not f.is_symlink()
            and (f.name in allow or f.suffix == ".png"),
            "inspect extra file " + f.name,
        )


def main():
    jobs = json.loads(text(LIVE / "tasks.json"))
    plan = json.loads(text(ROOT / "plan.json"))
    pages = json.loads(text(ROOT / "pages.json"))
    git = lambda *args: subprocess.check_output(
        ["git", *args], cwd=LIVE.parent, text=True
    ).strip()
    require(
        git("branch", "--show-current") == "claude/lafz-34"
        and git("rev-parse", "HEAD")
        == json.loads(text(Path("reports/m36/plan.json")))["worker"]
        and not git("status", "--porcelain"),
        "inspect worker checkout",
    )
    require(len(pages) == 200 and len(plan) == 630, "inventory")
    for p in pages.values():
        for t in p["tiles"]:
            require(
                hashlib.sha256(file(LIVE / "inputs/m37" / t[0])).hexdigest() == t[-1],
                t[0],
            )
    counts = Counter()
    problems = []
    for name, j in plan.items():
        task = jobs[name]
        require(
            task["needs"] == j["needs"]
            and text(LIVE / "assignments" / (name + ".md")) == j["text"],
            name,
        )
        if name.startswith("x37-"):
            require(
                file(ROOT / (name + ".json"))
                == file(LIVE / "inputs/m37" / (name + ".json")),
                name,
            )
        state = task["state"]
        if state == "queued" and all(
            jobs[d]["state"] == "accepted" for d in task["needs"]
        ):
            state = "ready"
        counts[state] += 1
        if state in ("review", "accepted"):
            run = task["run"]
            require(re.fullmatch(name + "-[a-f0-9]{12}", run), "run id")
            try:
                review(LIVE / "reports" / run, name, pages)
            except (ValueError, KeyError, OSError, csv.Error, TypeError) as err:
                problems.append((run, str(err)))
    print(counts, problems)
    require(not problems, "inspect flagged runs before review")


if __name__ == "__main__":
    main()
