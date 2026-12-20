"""Cross-check archive lineage, source direction, local boundaries and form rows."""
import base64, gzip, json
from collections import Counter
from audit import rows
from coverage13 import inventory, wikirows
from frequency import news, norm, TOKEN
from reader14 import aliases, selected, OUT


def payload(filename):
    html = (
        (OUT / filename).read_text().split('id="data">', 1)[1].split("</script>", 1)[0]
    )
    return json.loads(gzip.decompress(base64.b64decode(html)))


def check():
    public = payload("Lafz-web-preview.html")
    assert not public["extra"] and not any(
        e["k"] in ("Selected", "Editorial") for e in public["entries"]
    )
    assert not any(
        note.startswith("Project spelling link")
        for e in public["entries"]
        for _, note in e["f"]
    )
    del public
    db = payload("Lafz.html")
    m15 = bool(db.get("wiki"))
    m18 = len(db["extra"]["monoUr"]) > 1762
    actual = {k: len(v) for k, v in db["extra"].items()}
    assert actual == dict(
        englishUr=52996 if m15 else 53009,
        englishPhrases=4944 if m15 else 4949,
        englishHi=722,
        monoUr=3669 if m18 else 1762 if m15 else 922,
        monoHi=1346,
        sagar=16721,
        ar=68,
        fa=24,
        german=1885,
        french=1495,
        platts=537 if m15 else 519,
    ), actual
    original = {(r[0].lower(), r[4]) for r in db["tables"] if r[3] == "ur"}
    experiment = {
        (r[0].lower(), r[1])
        for k in ["englishUr", "englishPhrases"]
        for r in db["extra"][k]
    }
    assert (
        len(experiment),
        len(experiment - original),
        len({w for w, t in experiment} - {w for w, t in original}),
    ) == ((57813, 53911, 17304) if m15 else (57831, 53929, 17307))
    for row in db["extra"]["platts"]:
        assert base64.b64decode(row[6]).startswith(b"\x89PNG")
    sel = selected()
    assert len(sel) == 43
    sel = {k: [v] for k, v in sel.items()}
    if m18:
        import reader18

        sel.update(reader18.additions())
        assert len(sel) == 110
    assert {e["w"] for e in db["entries"] if e["k"] == "Selected"} == set(sel)
    editorial = [e for e in db["entries"] if e["k"] == "Editorial"]
    assert not set(sel) & {e["w"] for e in editorial}
    print(
        "Editorial", len(editorial), Counter(s["m"] for e in editorial for s in e["s"])
    )
    assert sum(len(e["s"]) for e in editorial) == (173 if m18 else 188)
    for e in db["entries"]:
        if e["k"] == "Selected":
            assert [(s["g"], s["u"]) for s in e["s"]] == [
                (en, url) for en, pos, url in sel[e["w"]]
            ]
    for l, p in [("ur", "Urdu-Reader-7.zip"), ("hi", "Hindi-Reader-2.zip")]:
        h, f, t = inventory(l)
        allkeys = {norm(l, r[0]) for r in rows(OUT / p)}
        additions = {w for w, _, _ in aliases(l)}
        assert allkeys == h | f | additions
        baseline = h | f | t
        inc = additions - baseline
        tablelinks = {w for _, w, *_ in db["extra"]["english" + l.title()]}
        print(l, "new alias keys outside tables", len(inc))
        for label, corpus in [
            ("news", news(l)[0].items()),
            ("wiki", ((w, c) for w, c, d, r in wikirows(l))),
        ]:
            total = core = alias = extra = 0
            for w, n in corpus:
                total += n
                if w in baseline:
                    core += n
                elif w in inc:
                    alias += n
                elif w in tablelinks:
                    extra += n
            print(
                l,
                label,
                total,
                "core+tables / with aliases / with all edition links",
                *[
                    round(100 * n / total, 3)
                    for n in [core, core + alias, core + alias + extra]
                ]
            )
        entries = [e for e in db["entries"] if e["l"] == l]
        attested = set()

        def add(text):
            seq = list(TOKEN[l].finditer(text))
            attested.update(norm(l, m[0]) for m in seq)
            attested.update(
                norm(l, text[a.start() : b.end()])
                for a, b in zip(seq, seq[1:])
                if text[a.end() : b.start()].isspace()
            )

        for e in entries:
            for sense in e["s"]:
                for x in sense["x"]:
                    add(x[0])
        forms = set()
        for e in entries:
            for title, a, b, rs in e.get("grid", []):
                assert e["k"] in ("Hindi", "Reader") and e["p"] in ("noun", "verb")
                if title == "Declension":
                    assert len(rs) == 3 and norm(l, e["w"]) == rs[0][1]
                for _, left, right in rs:
                    assert left and right
                    forms.update((left, right))
        wiki = len(forms & attested)
        for item in db["parallel"]:
            if item[0] == l:
                add(item[2])
        print(
            l,
            "distinct table spellings / with Wiktionary examples / also enabling Tatoeba",
            len(forms),
            wiki,
            len(forms & attested),
        )
    print("M14 archive, source and profile checks passed")


if __name__ == "__main__":
    check()
