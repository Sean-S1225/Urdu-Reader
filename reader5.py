"""Build separate, source-traceable dictionaries directly from pinned inputs."""
import argparse, json, re, zipfile, subprocess, hashlib
from pathlib import Path
from collections import Counter, defaultdict
from urllib.parse import quote
from build import source, sources, normalize, table_forms
from lexical import Lexicon, Form, Sense, identifier
import cldr, modern, source_index

ROOT = Path("artifacts")
REPORT = Path("reports/reader5")
NAMES = {
    "Reader": "Urdu Reader EN 5",
    "Editorial": "Urdu Editorial EN 5 · AI-assisted",
    "Terminology": "Urdu Terminology EN 5",
}
RULES = {"verb": "v", "adj": "adj", "noun": "n"}
SCRIPT = re.compile(r"[ء-غف-يٹ-ۓ]+(?: [ء-غف-يٹ-ۓ]+)*")


def archive(pack):
    return ROOT / f"Urdu-{pack}-5.zip"


def wiktionary(r, s, spelling, method):
    lang = r["lang_code"]
    source_key, section = ("kaikki", "Urdu") if lang == "ur" else ("hindi", "Hindi")
    url = "https://en.wiktionary.org/wiki/" + quote(r["word"], safe="") + "#" + section
    return Sense(
        source_key,
        sources[source_key]["version"],
        s.get("id") or identifier(r["word"], r["pos"], s),
        lang,
        r["word"],
        r["pos"],
        spelling,
        method,
        " › ".join(s["glosses"]),
        "source text",
        "CC BY-SA 4.0",
        url,
        qualifiers=tuple(s.get("tags", []) + s.get("raw_tags", [])),
    )


def urdu(core):
    preferences = {
        (r["surface"], r["pos"]): int(r["score"]) for r in modern.table("preferences")
    }
    pointers = {}
    pure_forms = set()
    links = set()
    for r in map(json.loads, source("kaikki", "ur.jsonl").open()):
        w, pos = r["word"], r["pos"]
        if r["lang_code"] != "ur" or not re.search("[ء-ۿ]", w):
            continue
        forms = r.get("forms", [])
        if any(h.get("name") == "ur-verb" for h in r.get("head_templates", [])) and any(
            f.get("source") == "conjugation" for f in forms
        ):
            pos = "verb"
        for s in r["senses"]:
            for target in s.get("form_of", []):
                links.add(
                    Form(w, normalize(target["word"]), pos, "form of", "kaikki:form_of")
                )
        usable = [s for s in r["senses"] if s.get("glosses")]
        if not usable:
            continue

        def first(label, default):
            return next(
                (f["form"] for f in forms if label in f.get("tags", [])), default
            )

        gender = sorted(
            {
                t
                for f in forms
                if "canonical" in f.get("tags", [])
                for t in f["tags"]
                if t in ("masculine", "feminine")
            }
        )
        heading = " · ".join(
            filter(
                None,
                [first("canonical", w), first("romanization", ""), ", ".join(gender)],
            )
        )
        score = (
            2
            if pos == "verb" and w.endswith("نا")
            else int(any(f.get("source") == "declension" for f in forms))
        )
        entry = core.entry(
            "ur",
            w,
            pos,
            heading,
            ["kaikki", r.get("etymology_number"), r["pos"]],
            preferences.get((w, pos), score),
            RULES.get(pos, ""),
        )
        for s in usable:
            sense = wiktionary(r, s, w, "Urdu headword")
            if s.get("form_of"):
                pure_forms.add(sense.source_id)
            entry.add(sense)
        if normalize(w) != w:
            links.add(Form(normalize(w), w, pos, "spelling", "kaikki:normalization"))
        for text, label in table_forms(w, pos, forms):
            links.add(
                Form(
                    text,
                    w,
                    pos,
                    label.replace("error-unrecognized-form ", ""),
                    "kaikki:forms",
                )
            )
    # Drop pure cross-references only when all destinations are real entries.
    indexed = by_word(links)
    for key, e in core.entries.items():
        if all(s.source_id in pure_forms for s in e.senses):
            targets = {
                (f.lemma, f.pos)
                for f in indexed.get(e.word, [])
                if f.source == "kaikki:form_of" and e.pos == f.pos
            }
            if targets:
                pointers[key] = targets
        if (
            e.pos == "noun"
            and e.word in ("ممالک", "انتخابات")
            and all("plural of " in s.gloss for s in e.senses)
        ):
            pointers[key] = {
                (w, "noun")
                for w in (["ملک", "مملکت"] if e.word == "ممالک" else ["انتخاب"])
            }
    heads = {(e.word, e.pos) for k, e in core.entries.items() if k not in pointers}
    # Reserve genuine forms before doing collision checks on Hindi additions.
    core.forms = {
        f
        for f in links
        if f.surface and f.surface != f.lemma and (f.lemma, f.pos) in heads
    }
    return pointers, links


def resolve(core, pointers, links):
    # A newly mapped Hindi homograph isn't evidence for an Urdu inflection.
    # Cross-language links require a previously reviewed destination.
    reviewed = {(r["surface"], r["sense_id"]) for r in modern.table("senses")}
    heads = {
        (e.word, e.pos)
        for k, e in core.entries.items()
        if k not in pointers
        and any(
            s.source == "kaikki" or (e.word, s.source_id) in reviewed for s in e.senses
        )
    }
    for key, targets in pointers.items():
        if targets <= heads and all(t[0] != core.entries[key].word for t in targets):
            del core.entries[key]
    # Never let a reference-only article act as an inflection destination.
    core.forms = {
        f
        for f in links
        if f.surface and f.surface != f.lemma and (f.lemma, f.pos) in heads
    }


def by_word(links):
    out = defaultdict(list)
    for f in links:
        out[f.surface].append(f)
    return out


def mappings(r):
    # A tagged form alone may be inferred. Require the same source record's
    # literal Urdu parameter and a matching extracted Urdu form.
    explicit = {
        normalize(v.strip())
        for h in r.get("head_templates", [])
        if h["name"].startswith("hi-")
        for name, value in h.get("args", {}).items()
        if re.fullmatch(r"ur[0-9]*", name)
        for v in re.split("[,،]", value)
    }
    for f in r.get("forms", []):
        if "Urdu" not in f.get("tags", []):
            continue
        w = normalize(f["form"])
        if w in explicit and SCRIPT.fullmatch(w):
            yield w, f["form"]


def hindi(core, editorial, decisions):
    from dataclasses import replace

    reserved = {normalize(e.word) for e in core.entries.values()} | {
        normalize(f.surface) for f in core.forms
    }
    held = {t["surface"] for t in modern.table("holds")}
    choices = {(t["surface"], t["sense_id"]): t for t in modern.table("senses")}
    selected = {k[0] for k in choices}
    seen = set()
    for r in map(json.loads, source("hindi", "hi.jsonl").open()):
        if r["lang_code"] != "hi":
            continue
        pairs = dict(mappings(r))
        for s in r["senses"]:
            if not s.get("glosses") or s.get("form_of") or s.get("alt_of"):
                continue
            for w in sorted(
                {
                    normalize(f["form"])
                    for f in r.get("forms", [])
                    if "Urdu" in f.get("tags", [])
                }
            ):
                key = w, s.get("id")
                choice = choices.get(key)
                if choice:
                    seen.add(key)
                    if choice["edited_gloss"]:
                        original = wiktionary(r, s, w, "previously selected Hindi form")
                        editorial.entry("ur", w, choice["pos"], w, original.url).add(
                            replace(
                                original,
                                gloss=choice["edited_gloss"],
                                definition_method="AI-assisted adaptation",
                                qualifiers=(),
                            )
                        )
                reason = None
                if w not in pairs:
                    reason = "unconfirmed spelling"
                elif w in held:
                    reason = "previously held"
                elif w in selected and not choice:
                    reason = "outside reviewed selection"
                elif w in reserved:
                    reason = "Urdu headword or form collision"
                elif r["pos"] not in {
                    "noun",
                    "verb",
                    "adj",
                    "adv",
                    "postp",
                    "conj",
                    "phrase",
                    "proverb",
                    "intj",
                    "num",
                    "pron",
                    "det",
                    "particle",
                }:
                    reason = "category deferred"
                elif not re.search("[ऀ-ॿ]", r["word"]):
                    reason = "missing Devanagari"
                elif not s.get("id"):
                    reason = "missing source ID"
                elif re.search(
                    r"\b(?:alternative|misspelling|plural|inflection) (?:form |spelling )?of\b",
                    s["glosses"][-1],
                    re.I,
                ):
                    reason = "reference"
                if reason:
                    decisions.append([w, r["word"], s.get("id"), reason])
                    continue
                source_sense = wiktionary(
                    r, s, pairs[w], "Hindi template ur + Urdu form"
                )
                pos = r["pos"]
                # New mappings support exact lookup without speculative suffix expansion.
                rule = RULES.get(pos, "") if choice else ""
                e = core.entry(
                    "ur", w, pos, w + " · " + r["word"], source_sense.url, grammar=rule
                )
                e.add(source_sense)
    if choices.keys() - seen:
        raise ValueError(choices.keys() - seen)


def extras(editorial, terms):
    for name in ["modern", "current", "supplement"]:
        path = Path("lexicon", name + ".tsv")
        version = hashlib.sha256(path.read_bytes()).hexdigest()
        for i, t in enumerate(modern.table(name), 2):
            w, pos = t["surface"], t["pos"]
            entry = editorial.entry(
                "ur",
                w,
                pos,
                w,
                name,
                grammar=RULES.get(pos, "") if name == "modern" else "",
            )
            entry.add(
                Sense(
                    str(path),
                    version,
                    f"{path}#L{i}",
                    "ur",
                    w,
                    pos,
                    w,
                    "project entry",
                    t["gloss"],
                    "AI-assisted original",
                    "project terms pending",
                    "",
                )
            )
    wanted = set(Path("lexicon/cldr-ids.txt").read_text().splitlines())
    for key, w, en in cldr.pairs(normalize):
        if key not in wanted:
            continue
        wanted.remove(key)
        pos = "name" if key.startswith("territory.") else "noun"
        terms.entry("ur", w, pos, w, key).add(
            Sense(
                "cldr",
                "release-47",
                key,
                "ur",
                w,
                pos,
                w,
                "CLDR Urdu label",
                en,
                "parallel label",
                "Unicode-3.0",
                sources["cldr"]["license_url"],
            )
        )
    if wanted:
        raise ValueError(wanted)


def attach(core, editorial):
    destinations = [(pack, pack.heads()) for pack in (core, editorial)]
    for name in ["forms", "current-forms"]:
        for i, t in enumerate(modern.table(name), 2):
            form = Form(
                t["surface"],
                t["lemma"],
                t.get("pos", "noun"),
                t["analysis"],
                f"lexicon/{name}.tsv#L{i}",
            )
            matches = [
                pack for pack, heads in destinations if (form.lemma, form.pos) in heads
            ]
            if not matches:
                raise ValueError(t)
            for pack in matches:
                pack.forms.add(form)
    # The sibling gloss was formerly attached to the Urdu adjective itself.
    # Preserve its inflections when installed in a separate dictionary.
    editorial.forms.update(f for f in core.forms if f.lemma == "بڑا" and f.pos == "adj")


def collect():
    core, editorial, terms = Lexicon(), Lexicon(), Lexicon()
    decisions = []
    pointers, links = urdu(core)
    hindi(core, editorial, decisions)
    resolve(core, pointers, links)
    extras(editorial, terms)
    attach(core, editorial)
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "excluded.json").write_text(
        json.dumps(sorted(decisions, key=str), ensure_ascii=False)
    )
    return dict(Reader=core, Editorial=editorial, Terminology=terms)


def render(pack, lexicon):
    rows = []
    for e in lexicon.entries.values():
        first = e.senses[0]
        glosses = []
        for s in e.senses:
            if (pack == "Editorial") != s.editorial or s.url != first.url:
                raise ValueError(s)
            if pack == "Reader" and s.definition_method not in (
                "source text",
                "source table",
            ):
                raise ValueError(s)
            label = ", ".join(s.qualifiers)
            text = (f"({label}) " if label else "") + s.gloss
            if text not in glosses:
                glosses.append(text)
        if pack == "Terminology":
            credit = "Unicode CLDR 47 · " + first.source_id
        elif pack == "Editorial" and not first.url:
            credit = "AI-assisted editorial definition · speaker review pending"
        else:
            label = (
                ("AI-assisted adaptation · " if pack == "Editorial" else "")
                + "Wiktionary · "
                + {"hi": "Hindi", "ur": "Urdu", "en": "English translation table"}[
                    first.source_language
                ]
                + " ↗"
            )
            credit = {
                "type": "structured-content",
                "content": {"tag": "a", "href": first.url, "content": label},
            }
        rows.append(
            [
                e.word,
                "",
                e.pos,
                e.grammar,
                e.score,
                [e.heading, *glosses, credit],
                -1,
                "",
            ]
        )
    for surface, forms in sorted(by_word(lexicon.forms).items()):
        labels = defaultdict(set)
        for f in forms:
            labels[f.lemma].add(f.analysis)
        refs = [[w, [" / ".join(sorted(tags))]] for w, tags in sorted(labels.items())]
        rows.append([surface, "", "non-lemma", "", 0, refs, -1, ""])
    return rows


def inventory(pack, lexicon, report):
    stats = Counter()
    with (report / (pack + ".jsonl")).open("w") as f:
        for item in lexicon.inventory(pack):
            stats[item["kind"]] += 1
            print(json.dumps(item, ensure_ascii=False), file=f)
    return stats


def export(pack, lexicon):
    rows = render(pack, lexicon)
    stats = inventory(pack, lexicon, REPORT)
    meta = dict(
        title=NAMES[pack],
        format=3,
        sourceLanguage="ur",
        targetLanguage="en",
        author="Urdu Reader contributors",
    )
    if pack == "Terminology":
        meta.update(
            description="Matched English and Urdu labels by Unicode CLDR 47 concept ID.",
            attribution=Path("raw/cldr/LICENSE").read_text(),
            url=sources["cldr"]["license_url"],
        )
    else:
        meta.update(
            url="https://en.wiktionary.org/",
            attribution="English Wiktionary contributors via Kaikki / Wiktextract. See linked articles and their histories. Adapted formatting, selected senses, spelling normalization and inflection links. CC BY-SA 4.0 "
            + sources["kaikki"]["license_url"],
        )
        if pack == "Reader":
            meta.update(
                description="Source glosses only. Hindi mappings require explicit Urdu spellings. Selection, grammatical labels and form links include editorial decisions. No generated definitions."
            )
        else:
            meta.update(
                description="Optional AI-assisted definitions and edited glosses. Not independently verified."
            )
            meta[
                "attribution"
            ] += " Hindi glosses rewritten with AI assistance. Includes original AI-assisted Urdu Reader definitions. Local testing only."
    return write_pack(pack, lexicon, rows, stats, meta, archive(pack), "5")


def write_pack(pack, lexicon, rows, stats, meta, destination, version):
    write_banks(rows, meta, destination, version)
    return pack_stats(pack, lexicon, rows, stats, destination)


def write_banks(rows, meta, destination, version):
    meta["revision"] = identifier(meta, rows) + "." + version
    with zipfile.ZipFile(destination, "w") as z:

        def write(name, obj):
            z.writestr(
                zipfile.ZipInfo(name),
                json.dumps(obj, ensure_ascii=False, separators=(",", ":")),
                compress_type=8,
            )

        write("index.json", meta)
        write(
            "tag_bank_1.json",
            [[p, "partOfSpeech", 0, p, 0] for p in sorted({r[2] for r in rows})],
        )
        for i in range(0, len(rows), 5000):
            write(f"term_bank_{i//5000+1}.json", rows[i : i + 5000])
    subprocess.run(["node", "validate.cjs", destination], check=True)


def pack_stats(pack, lexicon, rows, stats, destination):
    heads = {e.word for e in lexicon.entries.values()}
    print(
        pack,
        len(heads),
        "headwords",
        stats["sense"],
        "senses",
        len(set(r[0] for r in rows)),
        "keys",
    )
    return dict(
        headwords=len(heads),
        senses=stats["sense"],
        keys=len(set(r[0] for r in rows)),
        sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
    )


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    ROOT.mkdir(exist_ok=True)
    stats = {k: export(k, p) for k, p in collect().items()}
    (REPORT / "manifest.json").write_text(json.dumps(stats, indent=2))
    source_index.generate(REPORT, NAMES)
