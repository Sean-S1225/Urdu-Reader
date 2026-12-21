"""Verify final payload against pinned extractions and archive lineage."""
from check14 import payload
from pathlib import Path
from audit import rows
import json
from collections import Counter
from audit15 import key, decisions, ROOT
from frequency import norm, TOKEN


def validate():
    web = payload("Lafz-web-preview.html")
    assert not web["wiki"] and not web["extra"] and not web["parallel"]
    del web
    local = payload("Lafz.html")
    db = local["extra"]
    rules = decisions()
    assert len(rules) == 92
    applied = Counter()
    for name in ("englishUr", "englishPhrases"):
        raw = json.loads((ROOT / (name + ".json")).read_text())
        expected = []
        for row in raw:
            rule = rules.get(key(row))
            if rule:
                applied[rule["decision"]] += 1
                if rule["decision"] == "hold":
                    continue
                if rule["decision"] == "context":
                    row.append(rule["note"])
            expected.append(row)
        assert expected == db[name]
    assert applied == {"hold": 18, "context": 42, "plausible": 32}, applied
    arc = Path("artifacts/community")
    assert [
        (r[0], r[5][0])
        for r in rows(
            arc
            / (
                "Urdu-in-Urdu-2.zip"
                if len(db["monoUr"]) > 1762
                else "Urdu-in-Urdu-1.zip"
            )
        )
    ] == [(w, g) for w, g, *_ in db["monoUr"]]
    assert [(r[0], r[5][0]) for r in rows(arc / "Urdu-Phrase-Links-2.zip")] == [
        (w, en) for en, w, *_ in db["englishPhrases"]
    ]
    assert len([r for r in db["platts"] if len(r) == 8]) == 40
    assert len(local["wiki"]) == 20175
    from examples15 import concordance_entries

    selection = concordance_entries(local["entries"])
    for l in ("ur", "hi"):
        forms = {
            w
            for e in selection
            if e["l"] == l
            for group in e.get("grid", [])
            for _, a, b in group[3]
            for w in (a, b)
        }

        def matches(line):
            tokens = list(TOKEN[l].finditer(line))
            return forms.intersection(
                [norm(l, x[0]) for x in tokens]
                + [
                    norm(l, line[a.start() : b.end()])
                    for a, b in zip(tokens, tokens[1:])
                    if line[a.end() : b.start()].isspace()
                ]
            )

        base = set()
        for e in local["entries"]:
            if e["l"] == l:
                for s in e["s"]:
                    for x in s["x"]:
                        base.update(matches(x[0]))
        parallel = set()
        for p in local["parallel"]:
            if p[0] == l:
                parallel.update(matches(p[2]))
        wiki = set()
        n = 0
        for lang, id, text, title in local["wiki"]:
            if l != lang:
                continue
            n += 1
            assert id.isdigit() and title and text.endswith("۔" if l == "ur" else "।")
            found = matches(text)
            assert found, (l, id, text)
            wiki.update(found)
        print(
            l,
            "sentences",
            n,
            "original selection forms",
            len(forms),
            "base",
            len(base),
            "with Tatoeba",
            len(base | parallel),
            "with Wikipedia alone",
            len(wiki),
            "all",
            len(base | parallel | wiki),
            flush=True,
        )
    print("M15 screening, sources, forms and export checks passed")


if __name__ == "__main__":
    validate()
