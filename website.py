"""Generate self-contained local HTML. No runtime API, accounts or CDN."""
import base64, gzip, json, re
from collections import defaultdict
from pathlib import Path
from build import sources
from english import translations, normalize
from coverage13 import wikirows
from distribution import verify
from previews import previews
from companions import REPORT, STANDARD, OUT, LANG
import quarantine32
import paradigms, details17, reader18, english27
from reader14 import apply_local
from functools import lru_cache


@lru_cache(maxsize=1)
def tables_by_id():
    return {**paradigms.extract("ur"), **paradigms.extract("hi")}


def records(path):
    with path.open() as f:
        yield from map(json.loads, f)


def payload(profile):
    if profile not in ("local", "web"):
        raise ValueError(profile)
    examples = defaultdict(list)
    for lang in LANG:
        for e in records(REPORT / f"{lang}-examples.jsonl"):
            verify(e, profile)
            if (
                e["language"] != lang
                or e["pack"] != "Examples" + LANG[lang]
                or e["kind"] != "example"
            ):
                raise ValueError(e["id"])
            examples[lang, e["article"], e["source_id"], e["gloss"]].append(
                [e[k] for k in ("text", "translation", "roman", "offsets", "labels")]
            )
    entries = {}
    table_targets = {}
    table_forms = set()
    counterparts = defaultdict(set)
    paths = [
        "reader6/Reader",
        "hindi/Hindi",
        "reader5/Terminology",
        "extended/ExtendedHindi",
        "extended/ExtendedUrdu",
    ]
    if profile == "local":
        paths.append("reader6/Editorial")
    for path in paths:
        for r in records(Path("reports/" + path + ".jsonl")):
            if r["pack"] != path.split("/")[-1]:
                raise ValueError(path)
            if r["kind"] == "form" and r["source"].split("#")[0] in (
                "lexicon/forms.tsv",
                "lexicon/current-forms.tsv",
            ):
                if profile == "web":
                    continue
            else:
                verify(r, profile)
            if r["kind"] == "form":
                for target in r["target_ids"]:
                    if target in table_targets:
                        if table_targets[target] != r["lemma"]:
                            raise ValueError(target)
                        table_forms.add((r["surface"], r["lemma"], r["analysis"]))
                        continue
                    entry = entries[target]
                    if r["lemma"] != entry["w"]:
                        raise ValueError(target)
                    entry["f"].append([r["surface"], r["analysis"]])
                continue
            if r["kind"] != "sense":
                raise ValueError(r["kind"])
            # The English index already carries the complete caption and citation.
            if r["source"] == "english_tables":
                table_targets[r["entry_id"]] = r["word"]
                continue
            lang, word, article = r["language"], r["word"], r["article"]
            pack = r["pack"]
            heading = r["heading"].split(" · ")
            roman = next(
                (
                    x
                    for x in heading[1:]
                    if re.search("[a-zāīū]", x)
                    and x not in ("masculine", "feminine", "feminine, masculine")
                    and not x.startswith("Urdu ")
                ),
                "",
            )
            entry = entries.setdefault(
                r["entry_id"],
                dict(w=word, l=lang, p=r["pos"], r=roman, k=pack, f=[], s=[], c=[]),
            )
            src = r["source_language"]
            if pack == "Hindi":
                for field in heading:
                    if field.startswith("Urdu "):
                        for u in field[5:].split(", "):
                            u = STANDARD["ur"](u)
                            counterparts["hi", r["entry_id"]].add(u)
                            counterparts["ur", u].add(word)
            ex = (
                examples.get((lang, article, r["source_id"], r["gloss"]), [])
                if pack in ("Reader", "Hindi") and src == lang
                else []
            )
            entry["s"].append(
                dict(
                    g=r["gloss"],
                    q=r["qualifiers"],
                    a=article,
                    u=r["url"],
                    m=r["definition_method"],
                    b=r["spelling_method"],
                    t=src,
                    x=ex,
                    i=r["source_id"],
                )
            )
    if profile == "local":
        apply_local(entries)
        if Path("reports/m17/mono18.json").exists():
            reader18.apply(entries)
    print("Paradigms", paradigms.attach(entries, tables_by_id()))
    print("Quarantine", quarantine32.screen(entries.values()))
    for eid, e in entries.items():
        e["c"] = sorted(counterparts[e["l"], eid if e["l"] == "hi" else e["w"]])
    parallel = (
        json.loads((REPORT / "parallel.json").read_text()) if profile == "local" else []
    )
    print(
        profile,
        len(entries),
        "entries",
        sum(len(s["x"]) for e in entries.values() for s in e["s"]),
        "linked examples",
        len(parallel),
        "parallel",
    )
    tables = list(translations(profile))
    wanted = {
        normalize(e["l"], e["w"])
        for e in entries.values()
        if e["k"] in ("Reader", "Hindi", "Terminology")
    }
    wanted.update(t[4] for t in tables)
    # Project only independent encyclopedia counts for eligible keys, never news.
    frequency = {
        w: [r, c, d]
        for l in LANG
        for w, c, d, r in wikirows(l)
        if w in wanted and d >= 5 and r <= 100000
    }
    return dict(
        notes=details17.attach(entries),
        frequency=frequency,
        tableForms=sorted(table_forms),
        tables=tables,
        entries=list(entries.values()),
        profile=profile,
        extra=previews() if profile == "local" else {},
        parallel=parallel,
        wiki=json.loads(Path("reports/m15/wiki.json").read_text())
        if profile == "local" and Path("reports/m15/wiki.json").exists()
        else [],
        notice=Path("raw/cldr/LICENSE").read_text(),
    )


def build(profile, shell_only=False):
    path = OUT / ("Lafz.html" if profile == "local" else "Lafz-web-preview.html")
    if shell_only:
        encoded = path.read_text().split('id="data">', 1)[1].split("</script>", 1)[0]
    else:
        data = json.dumps(
            payload(profile), separators=(",", ":"), ensure_ascii=False
        ).encode()
        encoded = base64.b64encode(
            gzip.compress(data, compresslevel=4, mtime=0)
        ).decode()
    font_css, licenses = details17.fonts()
    doc = (
        Path("site/index.html")
        .read_text()
        .replace("<!--GARDEN-->", Path("site/garden.svg").read_text())
        .replace(
            "/*CSS*/",
            font_css
            + Path("site/style.css").read_text()
            + Path("site/pages.css").read_text()
            + Path("site/reader.css").read_text()
            + Path("site/beta.css").read_text(),
        )
        .replace(
            "/*JS*/",
            Path("site/app.js")
            .read_text()
            .replace(
                "/*READER*/",
                Path("site/reader.js")
                .read_text()
                .replace("/*LICENSES*/ null", json.dumps(licenses)),
            )
            .replace("/*DIRECTIONS*/", Path("site/directions.js").read_text())
            .replace("/*BETA*/", Path("site/beta.js").read_text())
            .replace("/*PAGES*/", Path("site/pages.js").read_text())
            .replace("/*READING*/", Path("site/reading.js").read_text())
            .replace("/*PARADIGMS*/", Path("site/paradigms.js").read_text())
            .replace("/*SOURCES*/", Path("site/sources.js").read_text())
            .replace("/*ENGLISH*/", Path("site/english.js").read_text())
            .replace(
                "/*WORDNET*/ null",
                json.dumps(english27.exceptions(), separators=(",", ":")).replace(
                    "<", "\\u003c"
                ),
            )
            .replace("/*SENTENCES*/", Path("site/sentences.js").read_text()),
        )
        .replace("DATA_HERE", encoded)
    )
    path.write_text(doc)
    print(path, len(doc))


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser()
    cli.add_argument(
        "--shell-only",
        action="store_true",
        help="Reuse existing offline payloads when editing only the UI",
    )
    args = cli.parse_args()
    for profile in ("web", "local"):
        build(profile, args.shell_only)
    for layout in ("compact", "reference", "modern", "study"):
        href = "Lafz.html?design=" + layout + "#word/خیال"
        (OUT / f"Lafz-{layout.title()}.html").write_text(
            f'<!doctype html><meta charset="utf-8"><title>Lafz · {layout}</title>'
            f'<meta http-equiv="refresh" content="0;url={href}">'
            f'<a href="{href}">Open Lafz · {layout}</a>'
        )
    (OUT / "Lafz-Reading-Room.html").write_text(Path("site/gallery22.html").read_text())
