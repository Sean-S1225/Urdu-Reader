"""Measure FreeDict reverse candidates locally without republishing the dataset."""
from collections import defaultdict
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
    lookup = defaultdict(set)
    with tarfile.open(source("freedict_eng_hin", "eng-hin.tar.xz")) as archive:
        tei = archive.extractfile("eng-hin/eng-hin.tei")
        root = ET.parse(tei)
    for el in root.iter():
        el.tag = el.tag.split("}")[-1]
    entries = root.findall(".//entry")
    for entry in entries:
        word = entry.findtext("form/orth")
        for quote in entry.findall(".//cit[@type='trans']/quote"):
            term = normalize(" ".join("".join(quote.itertext()).split()))
            if word and TERM.fullmatch(term):
                lookup[term].add(word)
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
    print("missing examples", sorted(novel)[:: max(1, len(novel) // 12)])


if __name__ == "__main__":
    evaluate()
