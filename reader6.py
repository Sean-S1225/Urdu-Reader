"""Rebuild from Reader 5 inputs and a pinned, sense-level review ledger."""
import csv, json, zipfile
from collections import Counter
from pathlib import Path
from urllib.parse import quote
import reader5 as base
from lexical import identifier, Sense, Form
from english import translations, normalize
from build import source, sources

REPORT = Path("reports/reader6")


def evidence(core):
    for r in core.inventory("Reader"):
        if r["kind"] == "sense":
            yield "reader/" + identifier(r), (r["word"], r["gloss"], r["url"], None)
    for t in translations("web"):
        en, pos, caption, l, w, raw, roman, tags = t
        if l != "ur":
            continue
        url = "https://en.wiktionary.org/wiki/" + quote(en, safe="") + "#English"
        gloss = en + (" · " + caption if caption else "")
        s = Sense(
            "english_tables",
            sources["english_tables"]["version"],
            identifier(t),
            "en",
            en,
            pos,
            raw,
            "explicit translation",
            gloss,
            "source table",
            "CC BY-SA 4.0",
            url,
            qualifiers=(tags,) if tags else (),
        )
        yield "table/" + identifier(t), (w, gloss, url, s)
    for r in map(json.loads, source("hindi", "hi.jsonl").open()):
        if r["word"] != "ख़िताब":
            continue
        for w, raw in base.mappings(r):
            for row in r["senses"]:
                if row.get("id") and row.get("glosses"):
                    s = base.wiktionary(r, row, raw, "explicit Urdu form")
                    yield "hindi/" + s.source_id, (w, s.gloss, s.url, s)


def build():
    packs = base.collect()
    core, editor = packs["Reader"], packs["Editorial"]
    REPORT.mkdir(parents=True, exist_ok=True)
    records = {
        r["sense_id"]: r for r in editor.inventory("Editorial") if r["kind"] == "sense"
    }
    ledger = list(csv.DictReader(open("lexicon/replacements.tsv"), delimiter="\t"))
    needed = {key for d in ledger for key in d["evidence"].split()}
    refs = {k: v for k, v in evidence(core) if k in needed}
    removed = set()
    with (REPORT / "audit.tsv").open("w") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(
            [
                "Urdu",
                "Previous AI-assisted gloss",
                "Method",
                "Decision",
                "Source text or table caption",
                "Article",
                "Previous sense",
            ]
        )
        for d in ledger:
            sid = d["sense"]
            r = records.pop(sid)
            w, p = r["word"], r["pos"]
            keys = d["evidence"].split()
            if (
                w != d["word"]
                or identifier(r) != d["original_hash"]
                or bool(keys) != (d["decision"] == "replace")
                or d["decision"] not in ("replace", "partial", "different", "unmatched")
            ):
                raise ValueError(d)
            for key in keys:
                word, g, url, s = refs[key]
                if normalize("ur", w) != normalize("ur", word):
                    raise ValueError(key)
                if not s and word != w:
                    # Retain exact lookup for the superscript alef in وزیر اعلیٰ.
                    if w.replace("ٰ", "") != word or (word, p) not in core.heads():
                        raise ValueError((w, word, p))
                    core.forms.add(
                        Form(
                            w,
                            word,
                            p,
                            "spelling with superscript alef",
                            "kaikki:" + key,
                        )
                    )
                if s:
                    heading = (
                        w
                        + " · "
                        + (s.article if s.source == "hindi" else s.source_spelling)
                    )
                    if s.source == "english_tables" and s.source_spelling == w:
                        heading = w
                    core.entry(
                        "ur", w, p, heading, key, grammar=base.RULES.get(p, "")
                    ).add(s)
                removed.add(sid)
            out.writerow(
                [
                    w,
                    r["gloss"],
                    r["definition_method"],
                    d["decision"],
                    " | ".join(refs[k][1] for k in keys),
                    " ".join(refs[k][2] for k in keys),
                    sid,
                ]
            )
    if records:
        raise ValueError("Missing review decisions")
    for k, e in list(editor.entries.items()):
        e.senses = [
            s
            for s in e.senses
            if identifier(
                k, s.source, s.source_id, s.source_spelling, s.definition_method
            )
            not in removed
        ]
        if not e.senses:
            del editor.entries[k]
    retained = editor.heads()
    for form in editor.forms.copy():
        if (form.lemma, form.pos) not in retained:
            core.forms.add(form)
            editor.forms.remove(form)
    print(
        Counter(d["decision"] for d in ledger), Counter(k.split("/")[0] for k in refs)
    )
    for pack, lex in [("Reader", core), ("Editorial", editor)]:
        print(pack, base.inventory(pack, lex, REPORT))
        with zipfile.ZipFile(base.archive(pack)) as z:
            meta = json.loads(z.read("index.json"))
        del meta["revision"]
        meta["title"] = meta["title"].replace("EN 5", "EN 6")
        if pack == "Reader":
            meta[
                "description"
            ] += " Includes selected English translation tables with original sense captions. English parts of speech and captions describe English entries."
        base.write_banks(
            base.render(pack, lex), meta, Path(f"artifacts/Urdu-{pack}-6.zip"), "6"
        )


if __name__ == "__main__":
    build()
