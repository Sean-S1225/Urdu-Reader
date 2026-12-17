"""Post-build diagnostics only. Measure exact surface reach, never train on UD."""
from collections import Counter
from companions import LANG, STANDARD, OUT, REPORT
from pathlib import Path
from extended import BASE, archive
from audit import rows
import json


def evaluate(lang):
    name = LANG[lang]
    norm = STANDARD[lang]
    dev = (
        Path("raw/hi-dev.conllu")
        if lang == "hi"
        else Path("../UD_Urdu-UDTB/ur_udtb-ud-dev.conllu")
    )
    tokens = Counter(
        (norm(f[1]), f[3])
        for line in dev.open()
        if len(f := line.split("\t")) == 10
        and f[0].isdigit()
        and f[3] not in {"PUNCT", "SYM", "NUM", "X"}
    )
    known = set()
    print(lang, sum(tokens.values()), "tokens")
    for z in [
        *BASE[lang],
        archive(lang),
        *([OUT / "companions/Hindi-Reverse-1.zip"] if lang == "hi" else []),
        OUT / f"community/{name}-Concepts-1.zip",
    ]:
        keys = {norm(r[0]) for r in rows(z)}
        diff = keys - known
        known.update(keys)
        print(
            z.name,
            len(diff),
            "additional keys",
            sum(n for (w, p), n in tokens.items() if w in diff),
            "tokens including",
            sum(n for (w, p), n in tokens.items() if w in diff and p == "PROPN"),
            "proper names",
        )
    missing = Counter()
    for (w, p), n in tokens.items():
        if w not in known and p != "PROPN":
            missing[w] += n
    (REPORT / f"{lang}-gaps.json").write_text(
        json.dumps(missing.most_common(), ensure_ascii=False)
    )
    print("missing excluding names", missing.most_common(6))


if __name__ == "__main__":
    for lang in LANG:
        evaluate(lang)
