"""Additional Urdu-on-Urdu formats in the pinned Urdu edition."""
import json, re
from editions import ROOT, clean, valid, pages
from english import normalize
from pathlib import Path
from reader5 import write_banks


def definitions(t):
    prefix = re.split(r"(?m)^==|^\[\[(?:Category|زمرہ):", t.strip())[0].strip()
    if prefix:
        first, _, rest = prefix.partition("\n")
        if re.fullmatch(
            r"اردو\s*۔?\s*(?:محاورہ|اسم|مصدر|متعلق فعل|صفت|ضرب المثل)(?:\s*۔\s*[^\n]{1,18})?",
            clean(first),
        ):
            yield clean(rest)
    section = re.search(r"(?ms)^==\s*اردو\s*==[ \t]*$\n(.*?)(?=^==[^=]|\Z)", t)
    if not section:
        return
    pos = ""
    for line in section[1].splitlines():
        if line.startswith("=") or line.strip() == "محاورہ":
            pos = clean(line.strip("= "))
            continue
        if pos not in (
            "اسم",
            "فعل",
            "صفت",
            "محاورہ",
            "ضرب المثل",
            "مفہوم",
            "معنی",
            "اسم مذکر",
            "اسم مونث",
            "اسم مؤنث",
            "متعلق فعل",
        ):
            continue
        if line.startswith("#") and not line.startswith(("##", "#*", "#:")):
            yield clean(re.sub(r"^#\s*(?:\{\{لب\|ur\|[^{}]+\}\})?", "", line))
        elif pos == "ضرب المثل" and len(line.split()) > 4:
            yield clean(line)


def build():
    old = json.loads((ROOT / "monoUr.json").read_text())
    seen = {r[0] for r in old}
    new = []
    for w, t, rev in pages("ur"):
        word = normalize("ur", w)
        if word in seen or not re.fullmatch("[ء-غف-يٹ-ۓ ]+", word):
            continue
        for g in dict.fromkeys(definitions(t)):
            if (
                valid(g)
                and re.fullmatch("[ء-ۓ۔،؟ ؛٫۰-۹0-9.:()!،“”’‘/-]+", g)
                and len(re.findall("[ء-غف-يٹ-ۓ]", g)) >= 3
                and normalize("ur", g) != word
            ):
                new.append([word, g, w, rev])
    dest = Path("reports/m15")
    dest.mkdir(exist_ok=True, parents=True)
    (dest / "monolingual.json").write_text(json.dumps(new, ensure_ascii=False))
    print(
        len(new),
        len({r[0] for r in new}),
        len(old + new),
        len({r[0] for r in old + new}),
    )
    meta = dict(
        title="Urdu in Urdu 1 · local pilot",
        format=3,
        sourceLanguage="ur",
        targetLanguage="ur",
        author="Urdu Wiktionary contributors",
        url="https://ur.wiktionary.org/",
        attribution="Urdu Wiktionary contributors. Linked article revisions and histories. Selected, normalized and reformatted under CC BY-SA 4.0 subject to source exceptions. https://creativecommons.org/licenses/by-sa/4.0/",
        description="Experimental definitions and idioms in Urdu. No generated definitions. Speaker review pending.",
    )
    items = [
        [
            w,
            "",
            "ur",
            "",
            0,
            [g, "اردو ویکی لغت", "https://ur.wiktionary.org/w/index.php?oldid=" + rev],
            -1,
            "",
        ]
        for w, g, _, rev in old + new
    ]
    write_banks(items, meta, Path("artifacts/community/Urdu-in-Urdu-1.zip"), "1")


if __name__ == "__main__":
    build()
