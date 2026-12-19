"""Recover complete Urdu verb phrases printed across link boundaries."""
import json, re
from editions import pages, ROOT
from coverage13 import inventory
from english import normalize
from reader5 import write_banks
from pathlib import Path

LIGHT = "کرنا دینا ہونا لگانا بنانا لینا جانا رکھنا آنا کھانا اٹھانا دکھانا پانا مارنا ڈالنا رہنا پہنچانا لانا".split()
PHRASE = re.compile(
    r"\[\[([ء-ۓ]+(?: [ء-ۓ]+)?)\]\][ \t]+(" + "|".join(dict.fromkeys(LIGHT)) + ")"
)


def extract(text):
    block = re.search(r"(?ms)^== *انگریزی *== *$\n(.*?)(?=^==[^=]|\Z)", text)
    if not block:
        return
    heading = ""
    verb = False
    for line in block[1].splitlines():
        if line.startswith("="):
            heading = line.strip("= ")
            verb = False
        if line.strip() == "{{en-verb}}":
            verb = True
        if not (
            verb
            and heading in ("فعل", "فعل متعدی", "فعل لازم")
            and line.startswith("#")
        ):
            continue
        if line.startswith(("##", "#*", "#:")):
            continue
        line = re.sub(r"^#\s*(?:\{\{لب\|en\|[^{}]+\}\})?", "", line)
        for part in re.split("[۔،,;]", line):
            m = PHRASE.fullmatch(part.strip())
            if not m:
                continue
            phrase = normalize("ur", m[1] + " " + m[2])
            if re.fullmatch("[ء-غف-يٹ-ۓ ]+", phrase):
                yield phrase, heading


def build():
    result = []
    for w, t, rev in pages("ur"):
        if not re.fullmatch("[A-Za-z][a-zA-Z '-]*", w):
            continue
        result.extend([w, p, h, rev] for p, h in dict.fromkeys(extract(t)))
    existing = {
        (en, w) for en, w, *_ in json.loads((ROOT / "englishUr.json").read_text())
    }
    result = [r for r in result if tuple(r[:2]) not in existing]
    assert {("travel", "سفر کرنا"), ("promise", "وعدہ کرنا")} <= {
        (en, w) for en, w, *_ in result
    }
    heads, forms, tables = inventory("ur")
    phrases = {r[1] for r in result}
    print(
        "rows / pairs / English / phrases / new to core and tables / new also vs earlier edition",
        len(result),
        len({tuple(r[:2]) for r in result}),
        len({r[0] for r in result}),
        len(phrases),
        len(phrases - heads - forms - tables),
        len(phrases - heads - forms - tables - {w for _, w in existing}),
    )
    (ROOT / "englishPhrases.json").write_text(json.dumps(result, ensure_ascii=False))
    export(result, "1")


def export(result, version):
    items = [
        [
            w,
            "",
            "phrase",
            "",
            0,
            [
                en,
                "Urdu Wiktionary · listed under English verb · " + pos,
                "https://ur.wiktionary.org/w/index.php?oldid=" + rev,
            ],
            -1,
            "",
        ]
        for en, w, pos, rev in result
    ]
    meta = dict(
        title="Urdu Phrase Links EN " + version,
        format=3,
        sourceLanguage="ur",
        targetLanguage="en",
        author="Urdu Wiktionary contributors",
        url="https://ur.wiktionary.org/",
        attribution="Urdu Wiktionary contributors. See linked revisions and their histories. Selected, normalized and reversed under CC BY-SA 4.0 subject to source exceptions. https://creativecommons.org/licenses/by-sa/4.0/",
        description="Local research only. English verbs listing these complete Urdu phrases. Unreviewed. No inferred translations.",
    )
    if version == "2":
        meta[
            "description"
        ] = "Local experimental backlinks. AI-assisted screening excluded five doubtful links. Remaining entries need speaker review."
    write_banks(
        items,
        meta,
        Path(f"artifacts/community/Urdu-Phrase-Links-{version}.zip"),
        version,
    )


if __name__ == "__main__":
    build()
