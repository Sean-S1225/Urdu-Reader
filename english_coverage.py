"""Browsable supplement keys, sourced only from the web-eligible translation rows."""
from pathlib import Path
import json
from english import OUT, LANG, translations
from audit import rows


def build():
    kept = {
        l: {r[0] for r in rows(OUT / f"english/{name}-Table-Supplement-1.zip")}
        for l, name in LANG.items()
    }
    words = {l: {} for l in LANG}
    for en, pos, caption, l, w, raw, roman, tags in translations("web"):
        if w in kept[l]:
            words[l].setdefault(w, []).append([en, pos, caption, raw, roman, tags])
    for l in LANG:
        assert words[l].keys() == kept[l]
    data = json.dumps(
        words, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).replace("<", r"\u003c")
    template = (
        Path("site/coverage.html")
        .read_text()
        .replace("/*CSS*/", Path("site/style.css").read_text())
    )
    (OUT / "English-coverage.html").write_text(template.replace("DATA_HERE", data))


if __name__ == "__main__":
    build()
