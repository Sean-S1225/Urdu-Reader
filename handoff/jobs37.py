"""Generate research packets and append them atomically to the existing queue."""
import json, fcntl, os, shutil, subprocess
from pathlib import Path
from backlog36 import LIVE, SAFE, PRINT, FULL, act, digest, require, BRANCH

root = Path("reports/m37")
dest = LIVE / "inputs/m37"
jobs = {}


def add(name, body, needs=(), web=False):
    policy = (
        SAFE.replace("offline research", "research").replace(
            "No network,",
            "Public source pages and public scan viewers only. No bulk downloads, account use, contact, uploads, paid services,",
        )
        if web
        else SAFE
    )
    text = (
        "# "
        + name
        + "\n\n"
        + policy
        + "\n"
        + body
        + "\nKeep only the final requested data and REPORT.md. No helper scripts or edits after submission. Record uncertainty in the output.\n"
    )
    require(
        name not in jobs
        and name.replace("-", "").isalnum()
        and name.isascii()
        and name.islower(),
        name,
    )
    jobs[name] = dict(text=text, needs=list(needs))


cite = """ Record stable URLs, edition, editor, publisher, year, scan provenance, exact page identifiers, terms for text and images separately and date checked. Distinguish observations from unknowns. No rights assumptions from age or online availability. Block if inaccessible."""
for name, url in [
    ("asifiya", "https://www.maktabah.org/en/item/2370-farhang-asfiya-ur"),
    ("noor", "https://archive.org/details/NoorulLughatwithContents"),
]:
    gate = "u37-" + name + "-edition"
    add(
        gate,
        f"Investigate {name} starting at {url}. Compare available copies, confirm title and volume coverage. Propose one scan edition for an internal pilot. Write pages.tsv with columns id,volume,printed_page,url,locator. Select 20 distinct dictionary pages at evenly spaced quantiles of the combined dictionary body, spanning volumes. Verify every locator opens the intended page. Include a separate recommendation on whether even internal transcription is permitted. Codex must check before release."
        + cite,
        web=True,
    )
    for focus in [
        "typography and glyph inventory",
        "layout, entry boundaries and compounds",
        "reprint differences and missing leaves",
        "license chain and commercial reuse restrictions",
    ]:
        add(
            "u37-" + name + "-" + focus.split()[0].rstrip(","),
            f"Inspect {name} starting at {url}. Focus on {focus}. Document concrete evidence from at least three dispersed locations or authoritative records. Give precise implications for a transcription pilot and tests for failure."
            + cite,
            web=True,
        )
    for mode in ["text", "heads"]:
        for i in range(1, 21):
            task = (
                "Copy all entries, including full Urdu definitions, citations and punctuation. Flag opening and closing fragments."
                if mode == "text"
                else "Independently locate every main and nested head, reading marks and part of speech. Leave body empty. Inspect dots and joins twice."
            )
            add(
                f"u37-{name}-{mode}-{i:02}",
                f"Use only the accepted {gate} run ID from coordination/tasks.json and its pages.tsv row id {i}. Read just that public scan page under the approved internal scope. Never open other transcriptions. {task} Write result.json as an ordered array of objects with column, line, head, grammar, body, note. Use � for illegible spans. Preserve historical spelling. Report column counts, page identity, and clipping. Block if locator or approval is uncertain.",
                [gate],
                True,
            )

for i, focus in enumerate(
    [
        "Arabic versus Urdu Tesseract models",
        "Persian and multilingual Arabic script models",
        "historical extended Naskh print OCR",
        "open Naskh ground truth datasets",
        "Urdu Nastaliq versus Naskh recognition",
    ]
):
    add(
        f"p37-ocr-source-{i}",
        f"Investigate {focus}. Find two concrete reproducible local candidates or document failed leads. Report model IDs, hashes if supplied, model and software licenses, script inventory including ٹ ڈ ڑ ں ے پ چ ژ گ, training fonts and constraints. Give a matched experiment plan. No downloads or execution."
        + cite,
        web=True,
    )
for i in range(4):
    ids = list(range(i + 1, 38, 4))
    add(
        f"p37-glyph-{i}",
        f"Inspect coordination/inputs/ctx-UNR-0.png and ctx-UNR-1.png for IDs {ids}. Identify visible Urdu glyphs that distinguish Arabic, Persian and Urdu model coverage. Write glyphs.tsv with id, exact head, distinguishing letters, dot ambiguities and clipping. Do not normalize or use romanization to fill gaps. Verify all IDs.",
    )
add(
    "p37-ocr-protocol",
    """Write a preregistered protocol and synthetic scoring fixtures in REPORT.md for comparing Arabic, Urdu, Persian and extended Naskh OCR on the identical 37 Urdu crops. Hold segmentation and preprocessing constant, score raw NFC, folded diagnostic and Urdu-specific letter recall separately. Count abstentions and empty results. Specify blind adjudication and thresholds before testing. No execution.""",
)
for i, topic in enumerate(
    [
        "Urdu-English",
        "English-Urdu",
        "Hindi-Hindi",
        "Hindi-English",
        "Persian-Urdu",
        "Arabic-Urdu",
        "Urdu-Urdu excluding Asifiya and Noor",
        "regional Urdu idioms",
        "historical Hindustani",
        "Urdu proverbs",
    ]
):
    add(
        f"b37-{i:02}",
        f"Find three additional scanned dictionaries for {topic}, excluding Platts. Rank by scan quality, coverage and reuse clarity. Cite a representative leaf per viable candidate and deduplicate reprints."
        + cite,
        web=True,
    )

pages = json.loads((root / "pages.json").read_text())
assert len(pages) == 200
keys = list(pages)
for kind in ["full", "heads", "repeat"]:
    for i, k in enumerate(keys):
        if kind == "repeat" and i % 5 != 2:
            continue
        tiles = pages[k]["tiles"]
        rule = (
            FULL
            + " Save opening continuation as leading.txt or [none]. Flag unfinished tails."
            if kind != "heads"
            else "Leave tail empty. Independently double-check all Roman diacritics, vowel marks, Urdu dots and uncertain glyphs. Identify possible OCR confusions in note."
        )
        add(
            f"p37-{kind}-{k.lower()}",
            PRINT.replace("inputs/m36", "inputs/m37")
            + rule
            + f" Region {k}, y from 0 inclusive to {tiles[-1][4]} exclusive. Ignore running titles. Tiles in order "
            + ", ".join(t[0] for t in tiles),
        )
for i in range(0, 200, 4):
    names = keys[i : i + 4]
    edges = [
        (a, b)
        for a, b in zip(names, names[1:])
        if a[:-1] == b[:-1] or pages[b]["page"] == pages[a]["page"] + 1
    ]
    files = [
        (pages[a]["tiles"][-2][0], pages[a]["tiles"][-1][0], pages[b]["tiles"][0][0])
        for a, b in edges
    ]
    add(
        f"p37-joins-{i//4:02}",
        f"Inspect the following consecutive column boundaries in coordination/inputs/m37. Each triple shows two overlapping bottom strips and the following top strip. {files}. Write joins.tsv with from_file, to_file, final visible phrase, first visible phrase, continuation yes/no/unsure, reasoning. Check braces, broken compounds and page furniture. Preserve literal print and never complete unseen text.",
    )
dest.mkdir(exist_ok=True)
for lang in ["hi", "ur"]:
    rows = [
        r
        for r in map(
            json.loads,
            Path(f"reports/m24/candidates-{lang}.jsonl").read_text().splitlines(),
        )
        if r["draft"]
    ]
    for i in range(10):
        name = f"x37-{lang}-{i:02}"
        data = [
            {k: r[k] for k in ["text", "draft", "en", "source"]} for r in rows[i::10]
        ]
        (root / (name + ".json")).write_text(json.dumps(data, ensure_ascii=False))
        add(
            name,
            f"Review only coordination/inputs/m37/{name}.json. Check each conversion for word preservation, ambiguity, changed meaning, spacing and proper names. Write review.tsv with 1-based row, verdict (faithful, error, uncertain), problematic span and explanation. No guessed corrections. Verify {len(data)} rows.",
        )
# Bridge the gaps between two-page packets within each ten-page sequence.
for start in range(0, len(keys), 20):
    edges = [(keys[i - 1], keys[i]) for i in range(start + 4, start + 20, 4)]
    files = []
    for a, b in edges:
        assert (
            pages[b]["volume"] == pages[a]["volume"]
            and pages[b]["page"] == pages[a]["page"] + 1
        )
        files.append(
            (
                pages[a]["tiles"][-2][0],
                pages[a]["tiles"][-1][0],
                pages[b]["tiles"][0][0],
            )
        )
    add(
        f"p37-bridges-{start//20:02}",
        f"Check four page boundaries in coordination/inputs/m37. Each triple has two overlapping bottom strips then the next page top. {files}. Write joins.tsv with from_file, to_file, final visible phrase, first visible phrase, continuation yes/no/unsure, reasoning. Check braces, broken compounds and running titles. Preserve literal print.",
    )
assert len(jobs) == 630, len(jobs)


def guidance(name):
    if name.startswith(("p37-full-", "p37-heads-", "p37-repeat-")):
        return "Recheck Urdu ہ / ھ / ة, ی / ي, ک / ك, dots and Roman combining marks against the image. Describe uncertain shapes in note. Do not silently normalize them. Explain every empty full-reading tail, including braces. Checkpoint directly in result.json. Leave no scratch files or helper scripts. Finish all corrections before submitting. Never revisit a submitted run.\n"
    if name.startswith("u37-") and ("-heads-" in name or "-text-" in name):
        _, title, _, i = name.split("-")
        return f"The numeric row ID above can also be written {title}-{i}. Verify that exactly one of these IDs occurs, on data row {int(i)}, before reading. Block on mismatch.\n"
    return ""


def copy(src):
    target = dest / src.name
    if not target.exists():
        shutil.copyfile(src, target)
    require(digest(src) == digest(target), src.name)


for r in pages.values():
    for t in r["tiles"]:
        src = root / "scans" / t[0]
        require(digest(src) == t[-1], src.name)
        copy(src)
for p in root.glob("x37-*.json"):
    copy(p)
require(
    subprocess.check_output(
        ["git", "branch", "--show-current"], cwd=LIVE.parent, text=True
    ).strip()
    == BRANCH,
    "branch",
)
with (LIVE / "lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    path = LIVE / "tasks.json"
    q = json.loads(path.read_text())
    # Upgrade only known, untouched briefs while the claim lock is held.
    for name, j in jobs.items():
        if guidance(name) and name in q:
            f = LIVE / "assignments" / (name + ".md")
            require(
                f.is_file()
                and not f.is_symlink()
                and f.read_text() in (j["text"], j["text"] + guidance(name)),
                name,
            )
    for name, j in jobs.items():
        f = LIVE / "assignments" / (name + ".md")
        if guidance(name):
            if name not in q or (
                q[name]["state"] == "queued" and not q[name]["history"]
            ):
                j["text"] += guidance(name)
                if f.exists() and f.read_text() != j["text"]:
                    tmp = f.with_suffix(".new")
                    tmp.write_text(j["text"])
                    os.replace(tmp, f)
            elif f.read_text() == j["text"] + guidance(name):
                j["text"] += guidance(name)
        if not f.exists():
            f.write_text(j["text"])
        require(f.read_text() == j["text"], name)
        if name not in q:
            act(LIVE, q, "add", [name, *j["needs"]])
    (root / "plan.json").write_text(json.dumps(jobs, ensure_ascii=False))
    tmp = path.with_suffix(".m37")
    tmp.write_text(json.dumps(q, ensure_ascii=False, indent=2))
    os.replace(tmp, path)
print(len(jobs), sum(not j["needs"] for j in jobs.values()))
