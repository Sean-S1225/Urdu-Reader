"""Measure FreeDict reverse candidates locally without republishing the dataset."""
from collections import defaultdict, Counter
import csv, re
from pathlib import Path
from xml.etree import ElementTree as ET
import tarfile
from build import source
from audit import rows
from hindi import normalize, ZIP, TERM


def evaluate():
    bank = list(rows(ZIP))
    keys = {r[0] for r in bank}
    heads = {r[0] for r in bank if r[2] != "non-lemma"}
    del bank
    evidence = defaultdict(set)
    lookup = defaultdict(set)
    with tarfile.open(source("freedict_eng_hin", "eng-hin.tar.xz")) as archive:
        tei = archive.extractfile("eng-hin/eng-hin.tei")
        root = ET.parse(tei)
    for el in root.iter():
        el.tag = el.tag.split("}")[-1]
    entries = root.findall(".//entry")
    for number, entry in enumerate(entries, 1):
        word = entry.findtext("form/orth")
        for quote in entry.findall(".//cit[@type='trans']/quote"):
            term = normalize(" ".join("".join(quote.itertext()).split()))
            if word and TERM.fullmatch(term):
                lookup[term].add(word)
                evidence[term].add((number, word, entry.findtext("gramGrp/pos", "")))
    novel = lookup.keys() - keys
    print(
        "English entries",
        len(entries),
        "distinct Hindi strings",
        len(lookup),
        "not headwords",
        len(lookup.keys() - heads),
        "absent keys",
        len(novel),
    )
    print(
        "missing single words",
        sum(" " not in w for w in novel),
        "ambiguous missing keys",
        sum(len(lookup[w]) > 1 for w in novel),
    )
    print(
        "most ambiguous",
        [
            (w, len(lookup[w]))
            for w in sorted(lookup, key=lambda w: -len(lookup[w]))[:6]
        ],
    )
    # One English article and one word on each side reduce review workload.
    # Keep duplicates with different parts of speech out of this first queue.
    queue = {
        w: next(iter(evidence[w]))
        for w in novel
        if re.fullmatch("[ऀ-ॣॱ-ॿ]+", w)
        and len(evidence[w]) == 1
        and re.fullmatch("[A-Za-z]+", next(iter(lookup[w])))
    }
    print(
        "one article, single tokens",
        len(queue),
        Counter(row[2] for row in queue.values()).most_common(10),
    )
    path = Path("reports/hindi/freedict-review.tsv")
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(
            ["Hindi translation", "TEI entry ordinal", "English head", "English POS"]
        )
        for w in sorted(queue):
            writer.writerow([w, *queue[w]])
    # Negative control. A reverse link can be valid without sharing English wording.
    glosses = defaultdict(set)
    for w, _, pos, _, _, defs, *_ in rows(ZIP):
        if pos != "non-lemma":
            for text in defs[1:-1]:
                if isinstance(text, str):
                    glosses[w].update(
                        re.findall("[a-z]+", re.sub(r"^\([^)]*\)", "", text.lower()))
                    )
    sample = {
        w: next(iter(lookup[w])).lower()
        for w in heads & lookup.keys()
        if re.fullmatch("[ऀ-ॣॱ-ॿ]+", w)
        and len(evidence[w]) == 1
        and re.fullmatch("[A-Za-z]+", next(iter(lookup[w])))
    }
    print(
        "English head token in existing glossary",
        sum(en in glosses[w] for w, en in sample.items()),
        "of",
        len(sample),
    )
    print("missing examples", sorted(novel)[:: max(1, len(novel) // 12)])


if __name__ == "__main__":
    evaluate()
