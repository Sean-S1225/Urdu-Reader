"""Audit local cross-script records against the pinned source senses and ZIPs."""
import json
from collections import defaultdict
from extended import NAME, BASE, DIR, archive, NORM, convert, eligible
from audit import rows
from build import source, sources
from reader5 import wiktionary


def check(dst, src):
    existing = {NORM[dst](r[0]) for path in BASE[dst] for r in rows(path)}
    existing.update(["آم", "عام"] if dst == "ur" else ["आम"])
    definitions = defaultdict(set)
    for key, _, _, rules, score, defs, *_ in rows(archive(dst)):
        assert key not in existing and not rules and score < 0
        link = defs[-1]["content"]
        assert link["content"] == "Wiktionary · " + NAME[src] + " ↗"
        definitions[key, defs[0], link["href"]].update(defs[1:-1])
    records = list(map(json.loads, (DIR / f"Extended{NAME[dst]}.jsonl").open()))
    expected = defaultdict(set)
    pending = set()
    articles = defaultdict(set)
    db = "kaikki" if src == "ur" else "hindi"
    for r in records:
        assert r["definition_method"] == "source text" and r["source_language"] == src
        assert r["source"] == db and r["snapshot"] == sources[db]["version"]
        key = r["word"]
        articles[key].add(r["article"])
        method, word, rom = r["heading"].split(" · ")
        assert word == NORM[src](r["article"])
        if method.startswith("Generated"):
            assert eligible(rom, dst) and convert(rom, dst) == key
        else:
            assert method == "Explicit Hindi spelling"
        tags = ", ".join(r["qualifiers"])
        expected[key, r["heading"], r["url"]].add(
            (f"({tags}) " if tags else "") + r["gloss"]
        )
        pending.add(
            (r["article"], r["source_id"], r["url"], r["gloss"], tuple(r["qualifiers"]))
        )
    for row in map(json.loads, source(db, src + ".jsonl").open()):
        for sense in row["senses"]:
            if sense.get("glosses") and not (
                sense.get("alt_of") or sense.get("form_of")
            ):
                s = wiktionary(row, sense, row["word"], "audit")
                pending.discard((s.article, s.source_id, s.url, s.gloss, s.qualifiers))
    assert not pending and expected == definitions
    assert all(len(a) == 1 for a in articles.values())
    assert articles.keys() == {k for k, _, _ in definitions}
    print(dst, len(records), "source senses verified")


if __name__ == "__main__":
    check("ur", "hi")
    check("hi", "ur")
