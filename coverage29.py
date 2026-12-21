"""Private evaluation only. Repeated speakers read the same FLEURS prompt."""
import csv
from collections import defaultdict, Counter
from hashlib import sha256
import json
from pathlib import Path
from check14 import payload
from frequency import news, norm, TOKEN
from coverage13 import wikirows

OUT = Path("reports/m29")
LOCALES = {"ur": "ur_pk", "hi": "hi_in", "en": "en_us"}


def inputs():
    pins = json.loads(Path("docs/fleurs29.json").read_text())
    transcripts = {}
    for l, code in LOCALES.items():
        values = {}
        for split in ["train", "dev", "test"]:
            name = f"{code}-{split}.tsv"
            path = OUT / name
            if sha256(path.read_bytes()).hexdigest() != pins[name]:
                raise ValueError(name)
            for line in path.read_text().splitlines():
                idx, _, text, *_ = line.split("\t")
                if values.setdefault(idx, text) != text:
                    raise ValueError((idx, code))
        transcripts[l] = values
    return transcripts


def measure(db, texts, l):
    def tokens(lines):
        return {norm(l, w) for line in lines for w in TOKEN[l].findall(line)}

    articles = [
        e
        for e in db["entries"]
        if e["k"] in ("Reader", "Hindi", "Terminology") and e["l"] == l
    ]
    heads = {norm(l, e["w"]) for e in articles}
    tables = {norm(l, t[4]) for t in db["tables"] if t[3] == l}
    forms = {norm(l, f[0]) for e in articles for f in e["f"]}
    known = heads | forms | tables
    links = defaultdict(set)
    for split in ("test", "dev"):
        source = Path("reports/m26") / f"{l}-{split}.reverse.json"
        for w, readings in json.loads(source.read_text()).items():
            for lemma, pos, cell, status, line in readings:
                if status != "conflict" and norm(l, lemma) in heads:
                    links[norm(l, w)].add(norm(l, lemma))
    present = tokens(x[0] for e in articles for s in e["s"] for x in s["x"])
    aligned = set(texts[l]) & set(texts["en"])
    new = tokens(texts[l][i] for i in aligned) & heads - present
    concise = {
        i
        for i in aligned
        if 3 <= len(texts[l][i].split()) <= 12
        and 3 <= len(texts["en"][i].split()) <= 12
    }
    short = tokens(texts[l][i] for i in concise) & new
    print(
        l,
        "FLEURS prompts / English IDs / new head spellings / short pairs / short new",
        len(texts[l]),
        len(aligned),
        len(new),
        len(concise),
        len(short),
    )
    counts, _, tags = news(l)
    queue = []
    totals = Counter()
    for w, n in counts.most_common():
        (lemma, pos), _ = tags[w].most_common(1)[0]
        group = (
            "head"
            if w in heads
            else "form"
            if w in forms
            else "table"
            if w in tables
            else "name"
            if pos == "PROPN"
            else "prediction+lemma"
            if lemma in links.get(w, ())
            else "lemma"
            if lemma in known
            else "gap"
        )
        totals[group] += n
        if w not in known:
            queue.append([w, n, lemma, pos, group])
    assert totals.total() == counts.total()
    print(l, "tagged tokens", counts.total(), totals)
    with (OUT / f"{l}-missing.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(
            ["surface", "count", "majority lemma", "majority POS", "status"]
        )
        writer.writerows(queue)
    wiki = Counter()
    for w, n, docs, rank in wikirows(l):
        wiki["known" if w in known else "predicted" if w in links else "other"] += n
    print(l, "wiki", wiki.total(), wiki)


if __name__ == "__main__":
    db = payload("Lafz-web-preview.html")
    assert db["profile"] == "web"
    texts = inputs()
    print("Three-way IDs", len(set.intersection(*(set(v) for v in texts.values()))))
    for l in ["ur", "hi"]:
        measure(db, texts, l)
