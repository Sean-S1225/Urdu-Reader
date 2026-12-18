"""Compare exact dictionary keys, tagged lemmas and independent frequency evidence."""
from frequency import REPORT, LANG, OUT, news, norm
import csv, json
from audit import rows
from english import translations


def inventory(l):
    core = OUT / ("Urdu-Reader-6.zip" if l == "ur" else "Hindi-Reader-1.zip")
    heads, links = set(), set()
    for r in rows(core):
        (links if r[2] == "non-lemma" else heads).add(norm(l, r[0]))
    tables = {t[4] for t in translations("web") if t[3] == l}
    return heads, links, tables


def wikirows(l):
    with (REPORT / f"{l}-wiki.tsv").open() as f:
        for w, c, d, r in csv.reader(f, delimiter="\t"):
            yield w, int(c), int(d), int(r)


def measure(l):
    a, b, t = inventory(l)
    core = a | b
    known = core | t
    c, _, types = news(l)
    stats = json.loads((REPORT / f"{l}-stats.json").read_text())
    stats.update(news=c.total(), news_types=len(c))
    wiki = {}
    for w, n, d, r in wikirows(l):
        if w in c or d >= 5:
            wiki[w] = (n, d, r)
        for key, pool in [("wiki_core", core), ("wiki_tables", known)]:
            if w in pool:
                stats[key] = stats.get(key, 0) + n
    queue = []
    for w, n in c.most_common():
        lemma, pos = types[w].most_common(1)[0][0]
        if w in core:
            bucket = "news_core"
        elif w in t:
            bucket = "news_table_only"
        elif lemma in known:
            bucket = "news_lemma_only"
        elif pos == "PROPN":
            bucket = "news_names"
        else:
            bucket = "news_gap"
        stats[bucket] = stats.get(bucket, 0) + n
        count, docs, rank = wiki.get(w, (0, 0, 0))
        queue.append([w, lemma, pos, n, count, docs, rank, bucket])
    for name, data, header in [
        (
            "news",
            queue,
            [
                "surface",
                "lemma",
                "majority POS",
                "news tokens",
                "wiki tokens",
                "articles",
                "wiki rank",
                "status",
            ],
        ),
        (
            "gaps",
            [x for x in queue if x[-1] == "news_gap" and x[5] >= 5],
            [
                "surface",
                "lemma",
                "majority POS",
                "news tokens",
                "wiki tokens",
                "articles",
                "wiki rank",
                "status",
            ],
        ),
        (
            "wiki-gaps",
            [[w, *v] for w, v in wiki.items() if w not in known and v[1] >= 50],
            ["word", "tokens", "articles", "rank"],
        ),
    ]:
        with (REPORT / f"{l}-{name}.tsv").open("w") as f:
            writer = csv.writer(f, delimiter="\t")
            writer.writerow(header)
            writer.writerows(data)
    hints = {}
    for word in sorted(a):
        simple = word.replace("़", "") if l == "hi" else word.replace(" ", "")
        if simple != word:
            hints.setdefault(simple, []).append(word)
    for row in queue:
        row.append(", ".join(hints.get(row[0], [])))
    gaps = [r for r in queue if r[7] == "news_gap" and r[5] >= 5]
    print(
        l,
        len(gaps),
        sum(r[3] for r in gaps),
        sum(bool(r[8]) for r in gaps),
        sum(r[0] != r[1] for r in gaps),
    )
    print(l, stats)
    (REPORT / f"{l}-coverage.json").write_text(json.dumps(stats))

    return queue


if __name__ == "__main__":
    from pathlib import Path

    data = {l: measure(l) for l in LANG}
    path = OUT / "community" / "Vocabulary-review.html"
    path.write_text(
        Path("site/gaps.html")
        .read_text()
        .replace(
            "DATA_HERE", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
        )
    )
