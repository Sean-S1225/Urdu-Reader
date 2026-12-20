"""Build local research queues. Never use noncommercial evidence to generate packs."""
import json, csv, re
from pathlib import Path
from collections import defaultdict, Counter
from check14 import payload
from editions import pages, forward, clean
from english import normalize
from audit15 import key
from reader14 import selected
from companions import princeton
from coverage13 import inventory, wikirows
from frequency import news, norm
from reader14 import aliases
from reader18 import additions

OUT = Path("reports/m17")


def build():
    db = payload("Lafz.html")
    links = defaultdict(list)
    for k in ("englishUr", "englishPhrases"):
        for en, w, pos, r, *_ in db["extra"][k]:
            links[w].append((en, pos, r))
    prior = selected()
    reader = {e["w"] for e in db["entries"] if e["k"] == "Reader"} | set(prior)
    ed = defaultdict(list)
    for r in map(json.loads, open("reports/reader6/Editorial.jsonl")):
        if r["kind"] == "sense" and r["word"] not in prior:
            ed[r["word"]].append(r["gloss"])
    assert len(ed) == 186
    mono = {
        r[0]
        for r in json.load(open("reports/m14/monoUr.json"))
        + json.load(open("reports/m15/monolingual.json"))
    }
    tab = defaultdict(list)
    for en, _, _, l, w, *_ in db["tables"]:
        if l == "ur":
            tab[w].append(en)
    with (OUT / "editorial.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t")
        counts = Counter()
        changes = additions()
        for w, glosses in ed.items():
            decision = (
                "sourced label replaces AI"
                if w in changes
                else "partial evidence, retain optional"
                if links[w] or tab[w] or w in mono
                else "no equivalent in these indexes, retain optional"
            )
            counts[decision] += 1
            writer.writerow(
                [
                    w,
                    " | ".join(glosses),
                    ", ".join(en + " (" + p + ")" for en, p, _ in links[w]),
                    ", ".join(dict.fromkeys(tab[w])),
                    int(w in mono),
                    decision,
                ]
            )
        print(counts)
    with (OUT / "gaps.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t")
        for w, n in Counter(
            {
                r["key"]: int(r["count"])
                for r in csv.DictReader(
                    open("reports/m14/ur-triage.tsv"), delimiter="\t"
                )
                if r["key"] not in reader | set(ed) and links[r["key"]]
            }
        ).most_common():
            writer.writerow([w, n, ",".join(en for en, p, _ in links[w])])
    checks = defaultdict(list)
    concepts = defaultdict(set)
    for en, w, p, r, d, c, status in list(
        csv.reader(open("reports/m16/links.tsv"), delimiter="\t")
    )[1:]:
        if c and d == "0":
            concepts[en, w].add(status)
        if status == "check POS":
            checks[en].append((w, p, r, c))
    assert len(concepts) == 4519
    print(Counter(tuple(sorted(x)) for x in concepts.values()))
    unknown = []
    with (OUT / "conflicts.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t")
        for w, t, rev in pages("ur"):
            if w in checks:
                extracted = set(forward("ur", t))
                for word, pos, r, c in checks[w]:
                    assert rev == r and (word, pos) in extracted
                    writer.writerow([w, word, pos, c, rev, key([w, word, pos, r])])
            if re.fullmatch("[ء-ۓ ]+", w) and normalize("ur", w) not in mono:
                unknown.append([w, t, rev])
    print("unmatched Urdu pages", len(unknown))
    grammar = {"اسم": "noun", "فعل": "verb", "صفت": "adj", "متعلق فعل": "adv"}
    pos = defaultdict(set)
    for category, terms, g in princeton()[0]:
        for term in terms.split(", "):
            pos[term.replace("_", " ").lower()].add(category)
    totals = Counter()
    with (OUT / "grammar.tsv").open("w") as f:
        wr = csv.writer(f, delimiter="\t")
        for en, w, p, c, r, fp in csv.reader(
            (OUT / "conflicts.tsv").open(), delimiter="\t"
        ):
            cats = pos[en.lower()]
            status = (
                "also listed under source POS"
                if grammar[p] in cats
                else "category mismatch, verify heading"
            )
            totals[status] += 1
            wr.writerow(
                [
                    en,
                    w,
                    p,
                    c,
                    ",".join(sorted(cats)),
                    status,
                    "https://ur.wiktionary.org/w/index.php?oldid=" + r,
                ]
            )
    print(totals)
    assert sum(totals.values()) == 226
    print("New selected links from outside Editorial", len(changes.keys() - ed.keys()))
    h, f, t = inventory("ur")
    before = h | f | t | {w for w, _, _ in aliases("ur")} | set(prior)
    after = before | changes.keys()
    for name, tokens in [
        ("news", news("ur")[0].items()),
        ("wiki", ((w, n) for w, n, *_ in wikirows("ur"))),
    ]:
        total = old = new = 0
        for w, n in tokens:
            total += n
            old += n * (w in before)
            new += n * (w in after)
        print(name, total, old, new, new - old)
    print("Added keys", len(after - before))
    (OUT / "unparsed.json").write_text(json.dumps(unknown, ensure_ascii=False))


if __name__ == "__main__":
    build()
