"""Keep translated usage examples on their original Wiktionary sense."""
import json
from collections import Counter
from companions import REPORT, LANG, VALID, STANDARD, link, save
from build import sources, source
from reader5 import wiktionary
from lexical import identifier


def highlight(e, lang):
    text = e["text"]
    parts = []
    cursor = 0
    for start, end in e["offsets"]:
        if start > cursor:
            parts.append(text[cursor:start])
        parts.append(
            {"tag": "span", "style": {"fontWeight": "bold"}, "content": text[start:end]}
        )
        cursor = end
    if cursor < len(text):
        parts.append(text[cursor:])
    return {
        "type": "structured-content",
        "content": {"tag": "div", "lang": lang, "content": parts},
    }


def collect(lang):
    src = "kaikki" if lang == "ur" else "hindi"
    seen = set()
    counts = Counter()
    for r in map(json.loads, source(src, lang + ".jsonl").open()):
        word = STANDARD[lang](r["word"])
        if r["lang_code"] != lang:
            continue
        for s in r["senses"]:
            if not s.get("glosses") or s.get("form_of") or s.get("alt_of"):
                continue
            sense = wiktionary(r, s, r["word"], "headword")
            for e in s.get("examples", []):
                en = e.get("translation") or e.get("english")
                if (
                    e.get("type") != "example"
                    or not e.get("text")
                    or not en
                    or e.get("ref")
                ):
                    counts["other"] += 1
                    continue
                counts["translated"] += 1
                if (
                    not VALID[lang].fullmatch(word)
                    or not en.strip()
                    or not e["text"].strip()
                    or (e.get("english") and e["english"] != en)
                ):
                    counts["hold"] += 1
                    continue
                offsets = []
                for a, b in e.get("bold_text_offsets", []):
                    if 0 <= a < b <= len(e["text"]) and (
                        not offsets or a >= offsets[-1][1]
                    ):
                        offsets.append([a, b])
                uid = identifier(
                    lang, sense.article, sense.source_id, sense.gloss, e["text"], en
                )
                if uid in seen:
                    counts["duplicate"] += 1
                    continue
                seen.add(uid)
                yield dict(
                    id=uid,
                    pack="Examples" + LANG[lang],
                    kind="example",
                    language=lang,
                    word=word,
                    pos=r["pos"],
                    source=src,
                    snapshot=sense.snapshot,
                    article=sense.article,
                    source_id=sense.source_id,
                    gloss=sense.gloss,
                    qualifiers=sense.qualifiers,
                    url=sense.url,
                    text=e["text"],
                    translation=en,
                    roman=e.get("roman", ""),
                    offsets=offsets,
                    labels=e.get("tags", []) + e.get("raw_tags", []),
                    license=sense.license,
                    definition_method="source text",
                )
    print(lang, counts)


def build_examples(lang):
    bank = []
    with (REPORT / f"{lang}-examples.jsonl").open("w") as f:
        for e in collect(lang):
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
            labels = ", ".join([*e["qualifiers"], *e["labels"]])
            heading = "Usage · " + (f"({labels}) " if labels else "") + e["gloss"]
            defs = [heading, highlight(e, lang)]
            if e["roman"]:
                defs.append(e["roman"])
            defs.extend(
                [e["translation"], link("Wiktionary · " + LANG[lang] + " ↗", e["url"])]
            )
            bank.append([e["word"], "", e["pos"], "", -15, defs, -1, ""])
    save(
        "Examples",
        lang,
        bank,
        "Translated examples and phrases from individual Wiktionary senses. Quotations excluded.",
        "https://en.wiktionary.org/",
        "English Wiktionary contributors via Kaikki / Wiktextract. See linked articles and histories. Selected, normalized keys and formatted examples. CC BY-SA 4.0 "
        + sources["kaikki"]["license_url"],
    )


if __name__ == "__main__":
    REPORT.mkdir(exist_ok=True, parents=True)
    for l in LANG:
        build_examples(l)
