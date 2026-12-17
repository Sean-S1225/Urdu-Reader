"""Compare optional offline dictionaries without importing their records into Lafz."""
import csv, json, re
from collections import defaultdict, Counter
from audit import rows
from english import translations, normalize, OUT, LANG
from reader6 import REPORT
from lexical import identifier
from reader5 import write_banks
import zipfile


def build():
    # Only exact English labels, never definition substrings or transitive links.
    pairs = defaultdict(list)
    for l, name in LANG.items():
        for row in rows(OUT / f"community/{name}-Concepts-1.zip"):
            labels, definition, link = row[5][:3]
            for en in labels.split(", "):
                pairs[l, normalize(l, row[0]), en].append(
                    [link["content"]["content"], definition]
                )
    for row in rows(OUT / "english/English-Hindi-FreeDict-1.zip"):
        words, link = row[5]
        for w in words.split(" · "):
            pairs["hi", normalize("hi", w), row[0]].append(
                [link["content"]["content"], ""]
            )
    matched = defaultdict(list)
    for en, pos, caption, l, w, raw, roman, tags in translations("web"):
        key = l, w, en
        if key in pairs:
            matched[key].append(" · ".join(filter(None, [pos, caption, tags])))
    records = []
    for (l, w, en), captions in sorted(matched.items()):
        records.append([l, w, en, captions, pairs[l, w, en]])
    print("Exact pairs", Counter(r[0] for r in records))
    print("Spelling counts", Counter(l for l, w in {(r[0], r[1]) for r in records}))
    print(
        "FreeDict",
        sum(any(c.startswith("FreeDict") for c, g in r[-1]) for r in records),
    )
    data = json.dumps(records, ensure_ascii=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    (OUT / "community/Compare.html").write_text(
        open("site/compare.html").read().replace("DATA_HERE", data)
    )
    choices = {
        d["evidence"]: (d["editorial"], d["word"])
        for d in csv.DictReader(open("lexicon/community-review.tsv"), delimiter="\t")
    }
    selected = set()
    removed = set()
    # Candidate queue kept under community terms, outside the main audit.
    with (OUT / "community/Editorial-candidates.tsv").open("w") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(
            [
                "Urdu",
                "AI-assisted gloss",
                "Matching English label",
                "Concept definition",
                "Source",
                "Review",
            ]
        )
        n = 0
        for r in map(json.loads, open(REPORT / "Editorial.jsonl")):
            if r["kind"] != "sense":
                continue
            found = False
            for part in re.split("[,;] ", r["gloss"]):
                en = part.removeprefix("to ")
                for ref, g in pairs.get(("ur", normalize("ur", r["word"]), en), []):
                    found = True
                    key = identifier(r["word"], r["gloss"], en, g, ref)
                    use = choices.get(key) == (r["sense_id"], r["word"])
                    if use:
                        selected.add((r["word"], ref, g))
                        removed.add((r["word"], r["gloss"]))
                        del choices[key]
                    out.writerow(
                        [
                            r["word"],
                            r["gloss"],
                            en,
                            g,
                            ref,
                            "selected concept" if use else "held",
                        ]
                    )
            n += found
        print(n, "editorial records with exact concept label candidates")

    if choices:
        raise ValueError(choices)
    community_packs(selected, removed)


def community_packs(selected, removed):
    folder = OUT / "community"
    original = folder / "Urdu-Concepts-1.zip"
    chosen = []
    for row in rows(original):
        w = normalize("ur", row[0])
        key = (w, row[5][2]["content"]["content"], row[5][1])
        if key in selected:
            row[0] = w
            chosen.append(row)
            selected.remove(key)
    if selected:
        raise ValueError(selected)
    editor = OUT / "Urdu-Editorial-6.zip"
    remaining = []
    count = len(removed)
    for row in rows(editor):
        if row[2] == "non-lemma":
            continue
        key = (row[0], row[5][1])
        if key in removed:
            if len(row[5]) != 3:
                raise ValueError(row)
            removed.remove(key)
        else:
            remaining.append(row)
    if removed:
        raise ValueError(removed)
    print(
        count, "AI records omitted for noncommercial study", len(chosen), "concept rows"
    )
    retained = {r[0] for r in remaining}
    for row in rows(editor):
        if row[2] != "non-lemma":
            continue
        for bank, heads in [
            (remaining, retained),
            (chosen, {r[0] for r in chosen} - retained),
        ]:
            refs = [ref for ref in row[5] if ref[0] in heads]
            if refs:
                bank.append(row[:5] + [refs] + row[6:])
    for src, bank, name, title in [
        (
            original,
            chosen,
            "Urdu-Selected-Concepts-1",
            "Urdu · Selected concepts · noncommercial 1",
        ),
        (
            editor,
            remaining,
            "Urdu-Editorial-Community-6",
            "Urdu Editorial EN 6 · AI-assisted · community subset",
        ),
    ]:
        with zipfile.ZipFile(src) as z:
            meta = json.loads(z.read("index.json"))
        del meta["revision"]
        meta["title"] = title
        meta[
            "description"
        ] += " Selected subset for local noncommercial study. Pair with Reader 6."
        write_banks(bank, meta, folder / (name + ".zip"), name[-1])


if __name__ == "__main__":
    build()
