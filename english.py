"""English Wiktionary translation tables, independent of reversed Reader glosses."""
import re, json
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote
from companions import STANDARD, VALID, LANG, OUT, link
from distribution import allow
from build import source, sources
from audit import rows
from extended import BASE, archive
from english_extras import write
import modern

REPORT = Path("reports/english")


def normalize(l, text):
    text = STANDARD[l](" ".join(text.split()))
    return re.sub("[\u0658\u0670]", "", text) if l == "ur" else text


def translations(profile):
    allow("EnglishTables", profile)
    if not Path("raw/en-bilingual.jsonl").exists():
        raise FileNotFoundError("Run python3 extract_english.py first")
    path = source("english_tables", "en-bilingual.jsonl")
    seen = set()
    for r in map(json.loads, path.open()):
        en = r["word"]
        for t in r["translations"]:
            l = t.get("code") or t["lang_code"]
            raw = t.get("word", "")
            w = normalize(l, raw)
            if (
                not en.strip()
                or not VALID[l].fullmatch(w)
                or not re.search("[क-हक़-य़अ-औ]" if l == "hi" else "[ء-غف-يٹ-ۓ]", w)
            ):
                continue
            if t.get("lang_code", l) != l or t.get("lang") != LANG[l]:
                continue
            caption = t.get("sense", "").strip()
            if caption.lower() in ("translations", "translation"):
                caption = ""
            tags = tuple(
                dict.fromkeys(
                    [
                        *t.get("tags", []),
                        *t.get("raw_tags", []),
                        *t.get("topics", []),
                        t.get("note", ""),
                        t.get("translation") or t.get("english", ""),
                    ]
                )
            )
            row = (
                en,
                r["pos"],
                caption,
                l,
                w,
                raw,
                t.get("roman", ""),
                ", ".join(filter(None, tags)),
            )
            if row not in seen:
                seen.add(row)
                yield row


def analysis(lang, items):
    name = LANG[lang]

    def keys(path, heads=False):
        return {
            normalize(lang, r[0])
            for r in rows(path)
            if not heads or r[2] != "non-lemma"
        }

    core = BASE[lang][0]
    heads = keys(core, True)
    known = keys(core)
    old = known | keys(archive(lang))
    for path in BASE[lang][1:]:
        old.update(keys(path))
    if lang == "hi":
        old.update(keys(OUT / "companions/Hindi-Reverse-1.zip"))
    allkeys = old | keys(OUT / f"community/{name}-Concepts-1.zip")
    targets = {r[4] for r in items}
    novel = targets - known
    articlekeys = {
        normalize(lang, r["word"])
        for r in map(
            json.loads,
            source("kaikki" if lang == "ur" else "hindi", lang + ".jsonl").open(),
        )
        if r["lang_code"] == lang
    }
    stats = dict(
        pairs=len(items),
        english=len({r[0] for r in items}),
        targets=len(targets),
        reader_heads=len(heads),
        outside_heads=len(targets - heads),
        outside_articles=len(targets - articlekeys),
        novel=len(novel),
        single=sum(" " not in w and "-" not in w for w in novel),
        without_names=len({r[4] for r in items if r[4] in novel and r[1] != "name"}),
        beyond_options=len(targets - old),
        beyond_concepts=len(targets - allkeys),
    )
    print(lang, stats)
    with (REPORT / f"{lang}-additional.jsonl").open("w") as f:
        for en, pos, caption, l, w, raw, roman, tags in items:
            if w in novel:
                f.write(
                    json.dumps(
                        dict(
                            word=w,
                            source_spelling=raw,
                            english=en,
                            pos=pos,
                            caption=caption,
                            reading=roman,
                            tags=tags,
                            in_options=w in old,
                            in_community=w in allkeys,
                            article=w in articlekeys,
                        ),
                        ensure_ascii=False,
                    )
                    + "\n"
                )
    return stats, novel


def export(lang, items, novel):
    name = LANG[lang]
    base = "https://en.wiktionary.org/"
    attribution = (
        "English Wiktionary contributors via Kaikki / Wiktextract. See linked English articles and revision histories. Selected translation tables, normalized lookup keys and formatting. CC BY-SA 4.0 "
        + sources["english_tables"]["license_url"]
    )
    forward = defaultdict(list)
    supplement = []
    holds = (
        {normalize(lang, r["surface"]) for r in modern.table("holds")}
        if lang == "ur"
        else set()
    )
    for en, pos, caption, l, w, raw, roman, tags in items:
        label = " · ".join(filter(None, [raw, roman, tags]))
        forward[en, pos, caption].append(label)
        if w in novel and w not in holds:
            supplement.append(
                [
                    w,
                    "",
                    "translation",
                    "",
                    -15,
                    [
                        label,
                        en + " (" + pos + ")" + (" · " + caption if caption else ""),
                        link(
                            "Wiktionary · English translation table ↗",
                            base + "wiki/" + quote(en, safe="") + "#English",
                        ),
                    ],
                    -1,
                    "",
                ]
            )
    bank = []
    for (en, pos, caption), words in forward.items():
        bank.append(
            [
                en,
                "",
                pos,
                "",
                0,
                [
                    *([caption] if caption else []),
                    *words,
                    link(
                        "Wiktionary · English translation table ↗",
                        base + "wiki/" + quote(en, safe="") + "#English",
                    ),
                ],
                -1,
                "",
            ]
        )
    write(
        f"English → {name} · Wiktionary",
        f"English-{name}-Tables",
        "en",
        lang,
        bank,
        base,
        attribution,
        "Translation tables by English entry and caption. POS belongs to English.",
    )
    write(
        f"{name} · English table supplement",
        f"{name}-Table-Supplement",
        lang,
        "en",
        supplement,
        base,
        attribution,
        "English articles listing this spelling as a translation. POS and captions describe the English source. Overlap with optional packs is possible.",
    )


if __name__ == "__main__":
    REPORT.mkdir(exist_ok=True, parents=True)
    data = list(translations("local"))
    from integration import run_test

    stats = {}
    candidates = {}
    for l in LANG:
        items = [r for r in data if r[3] == l]
        stats[l], novel = analysis(l, items)
        candidates[l] = sorted(novel)

    def queries():
        (REPORT / "queries.json").write_text(json.dumps(candidates, ensure_ascii=False))

    queries()
    bases = [(l + "0", BASE[l][0]) for l in LANG]
    run_test("lookup-extended.mjs", bases)
    protected = json.loads((REPORT / "protected.json").read_text())
    for l, name in LANG.items():
        stats[l]["native_hits"] = len(protected[l])
        fresh = set(candidates[l]) - set(protected[l])
        export(l, [r for r in data if r[3] == l], fresh)
        candidates[l] = sorted(
            {r[0] for r in rows(OUT / f"english/{name}-Table-Supplement-1.zip")}
        )
        stats[l]["supplement"] = len(candidates[l])
        print(l, "native matches", len(protected[l]), "final", len(candidates[l]))
    queries()
    run_test(
        "lookup-extended.mjs",
        bases
        + [
            (l, OUT / f"english/{name}-Table-Supplement-1.zip")
            for l, name in LANG.items()
        ],
    )
    (REPORT / "coverage.json").write_text(json.dumps(stats, indent=2))
