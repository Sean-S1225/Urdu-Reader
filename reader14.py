"""Versioned form links and a separate source-only local Urdu Wiktionary pilot."""
import csv, json, zipfile
from collections import defaultdict
from pathlib import Path
from audit import rows
from english import normalize
from reader5 import write_banks
from editions import ROOT

OUT = Path("artifacts")


def aliases(l):
    for item in Path("lexicon/variants14.txt").read_text().split():
        if ("_" in item) != (l == "ur"):
            continue
        lemma = normalize(l, item.replace("_", " "))
        yield lemma.replace(" ", "").replace(
            "़", ""
        ), lemma, "Project spelling link · " + (
            "joined" if l == "ur" else "without nukta"
        )
    if l == "ur":
        yield "خوشبوئیں", "خوشبو", "Project form link · direct plural"
        yield "کیجیے", "کرنا", "Project form link · polite imperative"


def selected():
    data = ROOT / "englishUr.json"
    if not data.exists():
        return {}
    links = {(w, e): (p, rev) for e, w, p, rev in json.loads(data.read_text())}
    selection = {}
    for word, en in csv.reader(
        Path("lexicon/edition-selection.tsv").open(), delimiter="\t"
    ):
        pos, rev = links[word, en]
        selection[word] = (
            en,
            pos,
            "https://ur.wiktionary.org/w/index.php?oldid=" + rev,
        )
    return selection


def apply_local(entries):
    for l, pack in [("ur", "Reader"), ("hi", "Hindi")]:
        bylemma = defaultdict(list)
        for e in entries.values():
            if e["k"] == pack:
                bylemma[normalize(l, e["w"])].append(e)
        for key, word, note in aliases(l):
            for e in bylemma[word]:
                if key == "کیجیے" and e["p"] != "verb":
                    continue
                e["f"].append([key, note])
    # Only replace exact, single-sense AI entries. Preserve local form links.
    for word, (en, pos, url) in selected().items():
        targets = [
            e for e in entries.values() if e["k"] == "Editorial" and e["w"] == word
        ]
        if targets:
            (e,) = targets
            (old,) = e["s"]
            assert old["g"] == en and old["m"] == "AI-assisted original"
            assert {"اسم": "noun", "صفت": "adj", "متعلق فعل": "adv"}[pos] == e["p"]
        else:
            e = entries["urw:" + word] = dict(w=word, l="ur", f=[], c=[], r="")
        e.update(
            k="Selected",
            p="English · " + pos,
            s=[
                dict(
                    g=en, q=[], a=en, t="ur", u=url, i=en, x=[], m="linked label", b=""
                )
            ],
        )


def metadata(path):
    with zipfile.ZipFile(path) as z:
        meta = json.loads(z.read("index.json"))
    meta.pop("revision")
    return meta


def upgrade(l, name, prev):
    src = OUT / f"{name}-Reader-{prev}.zip"
    a = list(rows(src))
    allkeys = {normalize(l, r[0]) for r in a}
    heads = {normalize(l, r[0]): r[0] for r in a if r[2] != "non-lemma"}
    additions = []
    for key, word, note in aliases(l):
        if word not in heads or key in allkeys:
            raise ValueError((key, word))
        allkeys.add(key)
        additions.append([key, "", "non-lemma", "", 0, [[heads[word], [note]]], -1, ""])
    print(l, len(additions), "new links", flush=True)
    meta = metadata(src)
    meta["title"] = f"{name} Reader EN {prev+1}"
    meta[
        "description"
    ] = f"Based on Reader {prev}. Additional project spelling and form links are AI-assisted and await speaker review. No new definitions."
    write_banks(a + additions, meta, OUT / f"{name}-Reader-{prev+1}.zip", str(prev + 1))


def curated():
    sel = selected()
    assert len(sel) == 43
    src = OUT / "Urdu-Editorial-6.zip"
    old = list(rows(src))
    kept = []
    moved = []
    retired = []
    for r in old:
        if r[2] == "non-lemma" and r[5][0][0] in sel:
            assert len(r[5]) == 1
            moved.append(r)
        elif r[0] in sel:
            assert (
                r[5][1] == sel[r[0]][0]
                and "AI-assisted editorial definition" in r[5][2]
            )
            retired.append(r[0])
        else:
            kept.append(r)
    assert len(retired) == len(set(retired)) == 14
    meta = metadata(src)
    meta.update(
        title="Urdu Editorial EN 7 · AI-assisted",
        description="Local optional editorial pack. Fourteen sourced equivalents moved to Selected Links.",
    )
    write_banks(kept, meta, OUT / "Urdu-Editorial-7.zip", "7")
    meta = dict(
        title="Urdu Selected Links EN 1",
        format=3,
        sourceLanguage="ur",
        targetLanguage="en",
        author="Urdu Wiktionary contributors",
        url="https://ur.wiktionary.org/",
        attribution="Urdu Wiktionary contributors, see each linked revision and history. Selected, reversed and normalized, CC BY-SA 4.0 subject to source exceptions. https://creativecommons.org/licenses/by-sa/4.0/",
        description="Local research only. English headwords listing Urdu labels. AI-assisted selection, no generated definitions. Four project form links.",
    )
    items = [
        [
            w,
            "",
            "link",
            "",
            0,
            [en, "Listed by Urdu Wiktionary · English " + pos, url],
            -1,
            "",
        ]
        for w, (en, pos, url) in sel.items()
    ]
    print(
        len(items),
        "selected links",
        len(moved),
        "forms",
        len(retired),
        "retired",
        flush=True,
    )
    write_banks(items + moved, meta, OUT / "community/Urdu-Selected-Links-1.zip", "1")


if __name__ == "__main__":
    upgrade("ur", "Urdu", 6)
    upgrade("hi", "Hindi", 1)
    curated()
