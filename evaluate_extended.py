"""Read completed packs only. No evaluation data flows into the builds."""
from collections import Counter, defaultdict
import csv, json, re
from extended import NAME, archive, NORM
from build import source
from audit import rows
from pathlib import Path


def evaluate(lang):
    normalize = NORM[lang]
    data = json.loads(source("iwn_" + lang, "iwn-" + lang + ".json").read_text())[
        "data"
    ]
    words = {
        normalize(w.strip())
        for row in data
        for w in re.split("[،,]", row["word"])
        if w.strip()
    }
    dev = (
        Path("raw/hi-dev.conllu")
        if lang == "hi"
        else Path("../UD_Urdu-UDTB/ur_udtb-ud-dev.conllu")
    )
    tokens = Counter(
        normalize(fields[1])
        for line in dev.open()
        if len(fields := line.split("\t")) == 10 and fields[0].isdigit()
    )
    names = Counter(
        normalize(fields[1])
        for line in dev.open()
        if len(fields := line.split("\t")) == 10
        and fields[0].isdigit()
        and fields[3] == "PROPN"
    )
    print(
        lang,
        "WordNet spellings",
        len(words),
        "development tokens",
        sum(tokens.values()),
    )
    methods = defaultdict(set)
    for key, _, _, _, _, defs, *_ in rows(archive(lang)):
        methods[defs[0].split()[0]].add(key)
    for method, keys in methods.items():
        print(
            method,
            len(keys),
            "WordNet",
            len(keys & words),
            "dev types",
            len(keys & tokens.keys()),
            "dev occurrences",
            sum(tokens[k] for k in keys),
            "proper noun occurrences",
            sum(names[k] for k in keys),
        )
    if lang == "hi":
        with open("reports/hindi/freedict-review.tsv") as f:
            queue = {r["Hindi translation"] for r in csv.DictReader(f, delimiter="\t")}
        print(
            "FreeDict in WordNet",
            len(queue & words),
            "in Extended",
            len(queue & set.union(*methods.values())),
            "in dev",
            len(queue & tokens.keys()),
        )


if __name__ == "__main__":
    for language in NAME:
        evaluate(language)
