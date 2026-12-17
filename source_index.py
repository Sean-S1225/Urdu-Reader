"""Produce a self-contained offline reference from the sense inventories."""
import html, json
from pathlib import Path


def generate(root, packs, language="ur"):
    fields = "pack word pos gloss article source definition_method spelling_method url license source_id snapshot qualifiers source_spelling original_pos heading".split()
    data = []
    for pack in packs:
        with (root / (pack + ".jsonl")).open() as f:
            for record in map(json.loads, f):
                if record["kind"] == "sense":
                    data.append([record[k] for k in fields])
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    hindi = language == "hi"
    examples = (
        ["आम", "किताब", "विद्यालय", "पढ़ना", "ख़याल रखना", "کتاب"]
        if hindi
        else ["گیند باز", "विद्यालय", "آم", "عام", "بڑا", "ایمبولنس", "پولیس"]
    )
    filters = []
    for pack in packs:
        checked = "" if pack == "Editorial" else " checked"
        label = "Editorial · AI-assisted" if pack == "Editorial" else pack
        filters.append(
            f'<label><input type="checkbox" value="{pack}"{checked}> {label}</label>'
        )
    replacements = dict(
        TITLE="Hindi Reader 1" if hindi else "Urdu Reader 5",
        LANG=language,
        FILTERS=" ".join(filters),
        INITIAL=examples[0],
        EXAMPLES=json.dumps(examples, ensure_ascii=False),
        NOTE="",
        NOTICE="",
        DATA=payload,
    )
    if "Terminology" in packs:
        notice = html.escape(Path("raw/cldr/LICENSE").read_text())
        replacements.update(
            NOTE=" Editorial includes rewritten and original definitions. Unicode CLDR 47 labels use Unicode License v3.",
            NOTICE=f'<details><summary>Unicode notice</summary><pre style="white-space:pre-wrap">{notice}</pre></details>',
        )
    template = Path("provenance.html").read_text()
    for key, value in replacements.items():
        template = template.replace("__" + key + "__", value)
    (root / "index.html").write_text(template)
