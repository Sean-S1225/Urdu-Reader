"""Standalone English-to-Hindi FreeDict and noncommercial concept indexes."""
import re, tarfile, zipfile, json
from collections import defaultdict
from xml.etree import ElementTree as ET
from companions import LANG, OUT, link, HOME
from build import sources, source
from audit import rows
from reader5 import write_banks
from distribution import allow
from hindi import normalize, TERM


def write(title, file, src, dst, bank, url, notice, description, community=False):
    if not bank:
        raise ValueError(file)
    dest = OUT / ("community" if community else "english") / (file + "-1.zip")
    dest.parent.mkdir(exist_ok=True, parents=True)
    meta = dict(
        title=title + " 1",
        format=3,
        sourceLanguage=src,
        targetLanguage=dst,
        author="Urdu Reader contributors",
        description=description,
        url=url,
        attribution=notice,
    )
    write_banks(bank, meta, dest, "1")
    print(dest, len({r[0] for r in bank}), "keys", len(bank), "rows")


def freedict():
    allow("ForwardHindi", "local")
    url = sources["freedict_eng_hin"]["url"]
    with tarfile.open(source("freedict_eng_hin", "eng-hin.tar.xz")) as t:
        xml = t.extractfile("eng-hin/eng-hin.tei").read().decode()
        notice = "\n".join(
            t.extractfile("eng-hin/" + f).read().decode()
            for f in ("AUTHORS", "COPYING")
        )
    root = ET.fromstring(xml)
    for el in root.iter():
        el.tag = el.tag.split("}")[-1]
    bank = []
    for i, entry in enumerate(root.findall(".//entry"), 1):
        en = (entry.findtext("form/orth") or "").strip()
        if not en:
            continue
        pos = entry.findtext("gramGrp/pos", "")
        for j, sense in enumerate(entry.findall("sense"), 1):
            words = {}
            for quote in sense.findall(".//cit[@type='trans']/quote"):
                w = normalize(" ".join("".join(quote.itertext()).split()))
                if TERM.fullmatch(w):
                    words[w] = None
            if words:
                bank.append(
                    [
                        en,
                        "",
                        "translation",
                        "",
                        0,
                        [
                            " · ".join(words),
                            link(
                                f"FreeDict EN → HI · {pos} · entry {i}, sense {j}", url
                            ),
                        ],
                        -1,
                        "",
                    ]
                )
    write(
        "English → Hindi · FreeDict",
        "English-Hindi-FreeDict",
        "en",
        "hi",
        bank,
        url,
        "Anusaaraka / FreeDict 1.6 · selected and normalized translations, 2026-12-17. GPL-2.0-or-later. "
        + url
        + "\n"
        + xml.split("</teiHeader>")[0]
        + "\n"
        + notice,
        "Original English to Hindi direction. Includes phrases and paraphrases.",
    )


def concepts(lang):
    name = LANG[lang]
    allow("Concepts" + name, "community")
    path = OUT / f"community/{name}-Concepts-1.zip"
    groups = defaultdict(list)
    with zipfile.ZipFile(path) as z:
        notice = json.loads(z.read("index.json"))["attribution"]
    for w, _, pos, _, _, (words, gloss, credit), *_ in rows(path):
        groups[pos, words, gloss, credit["content"]["content"]].append(w)
    bank = []
    for (pos, words, gloss, label), targets in groups.items():
        for en in dict.fromkeys(words.split(", ")):
            en = re.sub(r"\((?:p|a|ip)\)$", "", en)
            if en:
                bank.append(
                    [
                        en,
                        "",
                        pos,
                        "",
                        -10,
                        [" · ".join(targets), gloss, link(label, HOME)],
                        -1,
                        "",
                    ]
                )
    write(
        f"English → {name} · IndoWordNet · noncommercial",
        f"English-{name}-Concepts",
        "en",
        lang,
        bank,
        HOME,
        notice + "\nIndexed by English synset member.",
        "Local noncommercial preview. Check the English concept before choosing a synonym.",
        True,
    )


if __name__ == "__main__":
    freedict()
    for l in LANG:
        concepts(l)
