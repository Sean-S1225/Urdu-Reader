"""Audit provenance, additions, isolation and corpus reach after the English build."""
from collections import Counter, defaultdict
from pathlib import Path
import base64, gzip, json, zipfile
from english import LANG, OUT, REPORT, BASE, normalize, translations
from audit import rows
from urllib.parse import quote


def audit_language(l, data):
    name = LANG[l]
    prefix = OUT / "english"
    groups = defaultdict(list)
    lookup = defaultdict(set)
    for en, pos, caption, lang, w, raw, roman, labels in data:
        if lang != l:
            continue
        text = " · ".join(filter(None, [raw, roman, labels]))
        groups[en, pos, caption].append(text)
        lookup[w].add(
            (text, en + " (" + pos + ")" + (" · " + caption if caption else ""))
        )
    bank = prefix / f"English-{name}-Tables-1.zip"
    with zipfile.ZipFile(bank) as z:
        meta = json.loads(z.read("index.json"))
        assert (meta["sourceLanguage"], meta["targetLanguage"]) == ("en", l)
    for (en, pos, caption), term in zip(groups, rows(bank), strict=True):
        assert (term[0], term[2]) == (en, pos)
        assert term[5][:-1] == ([caption] if caption else []) + groups[en, pos, caption]
        assert (
            term[5][-1]["content"]["href"]
            == "https://en.wiktionary.org/wiki/" + quote(en, safe="") + "#English"
        )
    base = {normalize(l, r[0]) for r in rows(BASE[l][0])}
    added = set()
    for w, _, _, _, _, gloss, *_ in rows(prefix / f"{name}-Table-Supplement-1.zip"):
        assert w not in base and tuple(gloss[:2]) in lookup[w]
        added.add(w)
    assert added == set(json.loads((REPORT / "queries.json").read_text())[l])
    assert not added.intersection(
        json.loads((REPORT / "protected.json").read_text())[l]
    )
    existing = set()
    for row in map(json.loads, (REPORT / f"{l}-additional.jsonl").open()):
        if row["in_community"]:
            existing.add(row["word"])
    dev = (
        Path("raw/hi-dev.conllu")
        if l == "hi"
        else Path("../UD_Urdu-UDTB/ur_udtb-ud-dev.conllu")
    )
    tokens = Counter(
        (normalize(l, f[1]), f[3])
        for line in dev.open()
        if len(f := line.split("\t")) == 10
        and f[0].isdigit()
        and f[3] not in {"PUNCT", "SYM", "NUM", "X"}
    )
    single = {w for w in added if " " not in w and "-" not in w}
    main = {
        w
        for en, pos, caption, lang, w, *_ in data
        if lang == l and pos != "name" and w in single
    }
    print(
        name,
        len(added),
        "supplement",
        len(single),
        "single",
        len(main),
        "single with non-name English POS",
        len(added - existing),
        "outside all optional keys",
    )
    for subset in [added, added - existing]:
        matched = Counter()
        for (w, pos), n in tokens.items():
            if w in subset:
                matched[w] += n
        print(
            "dev",
            len(matched),
            "types",
            sum(matched.values()),
            "tokens of",
            sum(tokens.values()),
            "proper nouns",
            sum(n for (w, pos), n in tokens.items() if w in subset and pos == "PROPN"),
            matched.most_common(8),
        )
    print(
        "not in any prior pack",
        [
            (w, list(sorted(lookup[w]))[0][1][:45])
            for w in sorted(main - existing)[:: max(1, len(main - existing) // 8)]
        ][:8],
    )


if __name__ == "__main__":
    data = list(translations("web"))
    for l in LANG:
        audit_language(l, data)
    for file in ("Lafz.html", "Lafz-web-preview.html"):
        blob = (
            (OUT / file).read_text().split('id="data">', 1)[1].split("</script>", 1)[0]
        )
        db = json.loads(gzip.decompress(base64.b64decode(blob)))
        assert [tuple(r) for r in db["tables"]] == data
        assert not {"concepts", "freedict"} & db.keys()
    print("English tables and supplements passed")
