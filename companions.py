"""Isolated optional Yomitan packs. No data upload or publication."""
import csv, json, re, tarfile, zipfile
from collections import defaultdict, Counter
from pathlib import Path
from build import source, sources, normalize
import hindi, hindi_sources, reader5
from distribution import allow
from audit import rows

OUT = Path("artifacts")
REPORT = Path("reports/companions")
LANG = {"ur": "Urdu", "hi": "Hindi"}
STANDARD = {"ur": normalize, "hi": hindi.normalize}
VALID = {"ur": reader5.SCRIPT, "hi": hindi.TERM}
HOME = "https://github.com/cfiltnlp/IWN-En"


def link(title, url):
    return {
        "type": "structured-content",
        "content": {"tag": "a", "href": url, "content": title},
    }


def save(kind, lang, bank, info, url, notice, community=False):
    name = LANG[lang]
    allow(kind + name, "community" if community else "local")
    label = {
        "Examples": "Usage examples",
        "Concepts": "IndoWordNet · noncommercial",
        "Reverse": "FreeDict reverse lookup",
    }[kind]
    path = OUT / ("community" if community else "companions") / f"{name}-{kind}-1.zip"
    path.parent.mkdir(exist_ok=True, parents=True)
    if not bank:
        raise ValueError("Empty bank")
    meta = dict(
        title=f"{name} · {label} 1",
        format=3,
        sourceLanguage=lang,
        targetLanguage="en",
        author="Urdu Reader contributors",
        description=info,
        url=url,
        attribution=notice,
    )
    reader5.write_banks(bank, meta, path, "1")
    print(path, len(bank), "rows", len({r[0] for r in bank}), "keys")


def reverse():
    hindi_sources.evaluate()
    with tarfile.open(source("freedict_eng_hin", "eng-hin.tar.xz")) as t:
        notices = "\n".join(
            t.extractfile("eng-hin/" + f).read().decode()
            for f in ["AUTHORS", "COPYING"]
        )
        header = (
            t.extractfile("eng-hin/eng-hin.tei")
            .read()
            .decode()
            .split("</teiHeader>")[0]
        )
    url = sources["freedict_eng_hin"]["url"]
    bank = []
    with open("reports/hindi/freedict-review.tsv") as f:
        for w, num, en, pos in list(csv.reader(f, delimiter="\t"))[1:]:
            bank.append(
                [
                    w,
                    "",
                    "reverse",
                    "",
                    -30,
                    [
                        f"English headword · {en} ({pos})",
                        f"Listed Hindi translation · {w}",
                        link(
                            f"FreeDict EN → HI 1.6 · reverse index · entry {num}", url
                        ),
                    ],
                    -1,
                    "",
                ]
            )
    save(
        "Reverse",
        "hi",
        bank,
        "Search English entries by their Hindi translations. English POS only. Unreviewed reverse links.",
        url,
        "Anusaaraka / FreeDict. Selected, normalized and reversed 2026-12-17. GPL-2.0-or-later. Original source "
        + url
        + "\n"
        + header
        + "\n"
        + notices,
    )


def princeton():
    index = defaultdict(set)
    with zipfile.ZipFile(source("pwn", "wordnet.zip")) as z:
        license = z.read("wordnet/LICENSE").decode()
        for pos in ["noun", "adj", "adv", "verb"]:
            for line in z.read("wordnet/data." + pos).decode().splitlines():
                if not line[:1].isdigit():
                    continue
                terms, gloss = line.split("|", 1)
                parts = terms.split()
                words = ", ".join(parts[4 : 4 + 2 * int(parts[3], 16) : 2])
                index[pos, words, gloss.strip()].add(parts[0])
    return index, license


def concepts():
    index, notice = princeton()
    banks = {l: [] for l in LANG}
    seen = set()
    stats = Counter()
    with source("iwn_links", "iwn-linked.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["type_link"] != "Direct":
                stats["indirect"] += 1
                continue
            pos = {"ADJECTIVE": "adj", "ADVERB": "adv", "VERB": "verb", "NOUN": "noun"}[
                r["english_category"]
            ]
            words = r["english_synset_words"]
            gloss = r["english_gloss"].strip()
            ids = index.get((pos, words, gloss), set())
            if len(ids) != 1 or r["iwn_category"] != r["english_category"]:
                stats["unverified"] += 1
                continue
            offset = next(iter(ids))
            stats["verified"] += 1
            for lang, name in LANG.items():
                for raw in re.split("[،,]", r[name.lower() + "_synset"]):
                    word = STANDARD[lang](" ".join(raw.replace("_", " ").split()))
                    key = (lang, word, pos, offset, r["iwn_id"])
                    if not VALID[lang].fullmatch(word) or key in seen:
                        continue
                    seen.add(key)
                    credit = f"IndoWordNet {r['iwn_id']} · direct concept · PWN 3.0 {pos} {offset} · CC BY-NC-SA 4.0"
                    banks[lang].append(
                        [
                            word,
                            "",
                            pos,
                            "",
                            -20,
                            [words.replace("_", " "), gloss, link(credit, HOME)],
                            -1,
                            "",
                        ]
                    )
    print(stats)
    for lang, bank in banks.items():
        save(
            "Concepts",
            lang,
            bank,
            "Noncommercial local preview. English words and gloss describe the linked concept. Check context.",
            HOME,
            sources["iwn_links"]["author"]
            + " https://aclanthology.org/L18-1728/ · CC BY-NC-SA 4.0 "
            + sources["iwn_links"]["license_url"]
            + " · Selected direct links, normalized spellings and aligned to Princeton WordNet 3.0.\n"
            + notice,
            True,
        )


if __name__ == "__main__":
    REPORT.mkdir(exist_ok=True, parents=True)
    reverse()
    concepts()
