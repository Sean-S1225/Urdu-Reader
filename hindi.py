"""Hindi Reader. Preserve the exact Hindi spelling and individual Wiktionary senses."""
import argparse, json, re, unicodedata
from pathlib import Path
from build import source, sources
from lexical import Form, Lexicon
from reader5 import wiktionary, mappings, render, inventory, write_pack
import source_index

ROOT = Path("artifacts")
REPORT = Path("reports/hindi")
ZIP = ROOT / "Hindi-Reader-1.zip"
TERM = re.compile(r"[ऀ-ॣॱ-ॿ]+(?:[ -][ऀ-ॣॱ-ॿ]+)*")


def normalize(word):
    return unicodedata.normalize(
        "NFC", re.sub("्[\u200c\u200d](?=[क-हक़-य़])", "्", word)
    )


def links(row, w, pos):
    for sense in row["senses"]:
        for prop, label in [
            ("form_of", "inflection"),
            ("alt_of", "alternative spelling"),
        ]:
            for target in sense.get(prop, []):
                target_word = normalize(target["word"])
                if TERM.fullmatch(target_word) and target_word != w:
                    yield Form(w, target_word, pos, label, "hindi:" + prop)
    for f in row.get("forms", []):
        origin = f.get("source")
        if origin not in ("conjugation", "declension", "inflection"):
            continue
        surface = normalize(f["form"])
        # Avoid swallowing auxiliaries and unrelated pronouns during word scans.
        if (
            surface == w
            or not TERM.fullmatch(surface)
            or surface.count(" ") != w.count(" ")
        ):
            continue
        tags = [t for t in f.get("tags", []) if not t.startswith("error-")]
        if not tags or "table-tags" in tags:
            continue
        if pos == "verb" and surface in (
            "मैं",
            "हम",
            "वह",
            "तुम",
            "आप",
            "तू",
            "ये",
            "वे",
            "यह",
        ):
            continue
        yield Form(surface, w, pos, " ".join(tags), "hindi:" + origin)


def grammar(word, pos, row):
    if pos == "verb":
        if word.endswith("ाना") and word not in {"जाना", "आना"}:
            return "v va"
        return "v" if word.endswith("ना") else ""
    if pos == "adj":
        return "adj" if word.endswith("ा") else ""
    if pos != "noun":
        return ""
    if any(
        f.get("source") == "declension" and normalize(f["form"]) == word + "एँ"
        for f in row.get("forms", [])
    ):
        return "nv"
    if word.endswith("ा"):
        # पिता and छात्रा do not alternate like लड़का.
        alternate = word[:-1] + "ों"
        return (
            "na"
            if any(
                f.get("source") == "declension" and normalize(f["form"]) == alternate
                for f in row.get("forms", [])
            )
            else ""
        )
    if re.search("[क-ह]़?$", word) and any(
        "feminine" in s.get("tags", []) for s in row["senses"]
    ):
        return "n nf"
    return "n"


def collect():
    lex = Lexicon()
    candidates = set()
    for row in map(json.loads, source("hindi", "hi.jsonl").open()):
        w = normalize(row["word"])
        pos = row["pos"]
        if row["lang_code"] != "hi" or not TERM.fullmatch(w):
            continue
        candidates.update(links(row, w, pos))
        senses = [
            s
            for s in row["senses"]
            if s.get("glosses") and not (s.get("alt_of") or s.get("form_of"))
        ]
        if not senses:
            continue
        roman = next(
            (
                f["form"]
                for f in row.get("forms", [])
                if "romanization" in f.get("tags", [])
            ),
            None,
        )
        # Never share Urdu spellings across homographs of the same Devanagari string.
        urdu = sorted({u for u, raw in mappings(row)})
        heading = " · ".join(
            filter(None, [w, roman, "Urdu " + ", ".join(urdu) if urdu else None])
        )
        rule = grammar(w, pos, row)
        # Feminine adjective and infinitive readings compete with homographic
        # nouns through explicit form links. Keep all senses visible.
        score = {"adj": 3, "v": 3, "v va": 3, "na": 2}.get(
            rule,
            int(any(f.get("source") == "declension" for f in row.get("forms", []))),
        )
        entry = lex.entry(
            "hi", w, pos, heading, ["hindi", row.get("etymology_number")], score, rule
        )
        for s in senses:
            entry.add(wiktionary(row, s, row["word"], "Hindi headword"))
    heads = lex.heads()
    lex.forms = {f for f in candidates if (f.lemma, f.pos) in heads}
    return lex


def build():
    ROOT.mkdir(exist_ok=True)
    REPORT.mkdir(parents=True, exist_ok=True)
    lex = collect()
    rows = render("Reader", lex)
    stats = inventory("Hindi", lex, REPORT)
    meta = dict(
        title="Hindi Reader EN 1",
        format=3,
        sourceLanguage="hi",
        targetLanguage="en",
        author="Hindi Reader contributors",
        url="https://kaikki.org/dictionary/Hindi/",
        description="Source definitions only. Devanagari lemmas and inflections, with Urdu spellings where explicitly documented. No generated translations. Local testing.",
        attribution="English Wiktionary contributors via Kaikki / Wiktextract. See article histories for contributors. Adapted formatting, Unicode normalization and grammatical links. CC BY-SA 4.0 "
        + sources["hindi"]["license_url"],
    )
    manifest = write_pack("Hindi", lex, rows, stats, meta, ZIP, "1")
    manifest.update(
        snapshot=sources["hindi"]["version"],
        multiword=len({e.word for e in lex.entries.values() if " " in e.word}),
        with_urdu=len(
            {e.word for e in lex.entries.values() if " · Urdu " in e.heading}
        ),
        forms=len({(f.surface, f.lemma) for f in lex.forms}),
    )
    (REPORT / "manifest.json").write_text(json.dumps(manifest, indent=2))
    source_index.generate(REPORT, ["Hindi"], "hi")


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    build()
