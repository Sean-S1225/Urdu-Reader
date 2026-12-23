"""Compare normalized direct keys, never publish the community records."""
from collections import Counter
import json
from pathlib import Path
from check14 import payload
from audit import rows
from coverage13 import wikirows
from frequency import news
import re, unicodedata

# Mirror the browser lookup key, including joiners and Arabic letter variants.
marks = re.compile("[ـً-ْٰ٘\u200b-\u200f\ufeff]")
letters = str.maketrans("كيه", "کیہ")


def norm(lang, word):
    text = marks.sub("", unicodedata.normalize("NFC", word))
    return " ".join(text.translate(letters).lower().split())


OUT = Path("reports/m39")


def measure(web, local, l, title):
    def concept(prefix):
        return rows(Path("artifacts/community") / f"{prefix}{title}-Concepts-1.zip")

    reader = [
        e for e in web["entries"] if e["l"] == l and not e["k"].startswith("Extended")
    ]
    heads = {norm(l, e["w"]) for e in reader}
    forms = {norm(l, w) for e in reader for w, _ in e["f"]}
    english = {r[0].lower() for r in web["tables"] if r[3] == l}
    tables = {norm(l, r[4]) for r in web["tables"] if r[3] == l}
    base = set(json.loads((OUT / "keys.json").read_text())[l])
    words = Counter(norm(l, r[0]) for r in concept(""))
    en = {r[0].lower() for r in concept("English-")}
    more = words.keys() - base
    ai = {
        norm(l, e["w"])
        for e in local["entries"]
        if e["k"] == "Editorial" and e["l"] == l
    }
    out = dict(
        heads=len(heads),
        native_keys=len(base),
        static_keys=len(heads | forms | tables),
        concept_keys=len(words),
        additional_keys=len(more),
        added_single=sum(" " not in w for w in more),
        additional_records=sum(words[w] for w in more),
        records_on_known=sum(words[w] for w in words.keys() & base),
        english=len(english),
        additional_english=len(en - english),
        ai_overlap=len(ai & words.keys()),
    )
    for name, corpus in [
        ("news", news(l)[0].items()),
        ("wiki", ((w, c) for w, c, d, r in wikirows(l))),
    ]:
        total = before = inc = 0
        added = Counter()
        for w, c in corpus:
            w = norm(l, w)
            total += c
            if w in base:
                before += c
            elif w in more:
                inc += c
                added[w] += c
        out[name] = [
            total,
            before,
            inc,
            round(100 * before / total, 3),
            round(100 * (before + inc) / total, 3),
        ]
        (OUT / f"{l}-{name}-added.json").write_text(
            json.dumps(added.most_common(200), ensure_ascii=False)
        )
    return out


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    web = payload("Lafz-web-preview.html")
    local = payload("Lafz.html")
    result = {
        l: measure(web, local, l, t) for l, t in [("ur", "Urdu"), ("hi", "Hindi")]
    }
    print(result)
    (OUT / "coverage.json").write_text(json.dumps(result, indent=2))
