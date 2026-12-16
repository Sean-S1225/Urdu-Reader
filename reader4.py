"""Extend Reader 3 without mutating its archive or reranking its existing entries."""
from pathlib import Path
import argparse
import json, zipfile, subprocess, hashlib
from collections import Counter
from build import normalize, sources
from audit import rows
import cldr, modern

BASE = Path("artifacts/Urdu-Reader-3.zip")
OUTPUT = Path("artifacts/Urdu-Reader-4.zip")


def build():
    keys = {normalize(r[0]) for r in rows(BASE)}
    additions = []
    audit = []

    def add(word, pos, rule, defs, src):
        word = normalize(word)
        if word in keys:
            raise ValueError((word, src))
        keys.add(word)
        additions.append([word, "", pos, rule, 0, defs, -1, ""])
        audit.append([word, pos, defs[0], src])

    wanted = set(Path("lexicon/cldr-ids.txt").read_text().splitlines())
    for key, w, en in cldr.pairs(normalize):
        if key not in wanted:
            continue
        wanted.remove(key)
        kind = key.split(".")[0]
        pos = "name" if kind == "territory" else "noun"
        context = dict(
            item="object or activity",
            language="language",
            territory="place or region",
            unit="unit of measure",
        )[kind]
        add(w, pos, "", [en, f"Unicode CLDR 47 · {context} · {key}"], key)
    if wanted:
        raise ValueError(wanted)
    for r in modern.table("current"):
        add(
            r["surface"],
            r["pos"],
            "",
            [r["gloss"], "Urdu Reader · editorial"],
            "editorial",
        )
    heads = {r[0] for r in additions}
    for r in modern.table("current-forms"):
        if r["lemma"] not in heads:
            raise ValueError(r)
        add(r["surface"], "non-lemma", "", [[r["lemma"], [r["analysis"]]]], "form")
    Path("artifacts/try4.html").write_text(
        Path("try.html")
        .read_text()
        .replace("</html>", Path("reading4.html").read_text() + "</html>")
    )
    license = Path("raw/cldr/LICENSE").read_text()
    with zipfile.ZipFile(BASE) as old, zipfile.ZipFile(OUTPUT, "w") as new:

        def write(name, obj):
            new.writestr(
                zipfile.ZipInfo(name),
                json.dumps(obj, ensure_ascii=False, separators=(",", ":")),
                compress_type=8,
            )

        index = json.loads(old.read("index.json"))
        index["title"] = "Urdu Reader EN 4"
        index["revision"] = (
            hashlib.sha256(
                BASE.read_bytes() + json.dumps(additions).encode()
            ).hexdigest()[:12]
            + ".4"
        )
        index[
            "description"
        ] += " · Selected bilingual labels aligned by ID from Unicode CLDR release-47, plus modern editorial entries."
        index["attribution"] += "\n\n" + sources["cldr"]["license_url"] + "\n" + license
        write("index.json", index)
        for name in old.namelist():
            if name != "index.json":
                new.writestr(zipfile.ZipInfo(name), old.read(name), compress_type=8)
        i = 1 + sum(n.startswith("term_bank_") for n in old.namelist())
        write(f"term_bank_{i}.json", additions)
    subprocess.run(["node", "validate.cjs", OUTPUT], check=True)
    Path("reports").mkdir(exist_ok=True)
    Path("reports/reader4-inventory.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2)
    )
    print(len(additions), Counter(x[3].split(".")[0] for x in audit))


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    build()
