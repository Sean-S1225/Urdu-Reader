"""Resolve reviewed references against the pinned extract, without corpus input."""
import csv, json
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote


def table(name):
    with Path("lexicon", name + ".tsv").open(encoding="utf8") as f:
        yield from csv.DictReader(f, delimiter="\t")


def additions(path, normalize):
    choices = {(t["surface"], t["sense_id"]): t for t in table("senses")}
    held = {t["surface"] for t in table("holds")}
    selected = {w for w, _ in choices}
    if (
        selected & held
        or len(selected) != 286
        or len(held) != 92
        or len(choices) != 322
    ):
        raise ValueError("Review partition has changed")
    grouped = defaultdict(list)
    audit = []
    for r in map(json.loads, path.open(encoding="utf8")):
        if r["lang_code"] != "hi":
            continue
        spellings = {
            normalize(f["form"])
            for f in r.get("forms", [])
            if "Urdu" in f.get("tags", [])
        }
        for w in sorted(selected & spellings):
            for sense in r["senses"]:
                sid = sense.get("id")
                t = choices.pop((w, sid), None)
                if not t:
                    continue
                if sense.get("alt_of") or sense.get("form_of"):
                    raise ValueError(sid)
                gloss = t["edited_gloss"] or sense["glosses"][-1]
                url = "https://en.wiktionary.org/wiki/" + quote(r["word"]) + "#Hindi"
                grouped[w, t["pos"], url].append(gloss)
                audit.append([w, t["pos"], gloss, "hindi", sid, url])
    if choices:
        raise ValueError(f"Sense IDs no longer match: {list(choices)[:3]}")
    for t in table("modern"):
        w, pos, gloss = t["surface"], t["pos"], t["gloss"]
        grouped[w, pos, ""].append(gloss)
        audit.append([w, pos, gloss, "editorial", "modern.tsv", ""])
    Path("reports").mkdir(exist_ok=True)
    Path("reports/additions.json").write_text(
        json.dumps(sorted(audit), ensure_ascii=False, indent=2)
    )
    for (w, pos, url), glosses in sorted(grouped.items()):
        credit = (
            {
                "type": "structured-content",
                "content": {
                    "tag": "a",
                    "href": url,
                    "content": "Adapted from Wiktionary · Hindi ↗",
                },
            }
            if url
            else "Urdu Reader · editorial"
        )
        yield w, pos, [w, *dict.fromkeys(glosses), credit]


def review():
    choices = {(r["surface"], r["sense_id"]): r for r in table("senses")}
    held = {r["surface"]: r["reason"] for r in table("holds")}
    with open("reports/source-review.tsv") as src, open(
        "reports/reviewed.tsv", "w"
    ) as out:
        rows = csv.reader(src, delimiter="\t")
        writer = csv.writer(out, delimiter="\t")
        writer.writerow([*next(rows), "decision", "final POS", "adapted gloss"])
        keys = set()
        for row in rows:
            w, sid = row[0], row[-1]
            keys.add(w)
            choice = choices.pop((w, sid), None)
            if choice:
                writer.writerow(
                    [*row, "use", choice["pos"], choice["edited_gloss"] or row[4]]
                )
            else:
                writer.writerow([*row, held.get(w, "other sense omitted"), "", ""])
    assert not choices and keys == set(held) | {t["surface"] for t in table("senses")}
    print(len(keys), "spellings accounted for,", len(held), "source spellings held")


if __name__ == "__main__":
    review()
