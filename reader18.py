"""A conservative, optional update. Only use labels with explicit Urdu edition revisions."""
from pathlib import Path
import csv, json, re
from collections import defaultdict, Counter
from reader14 import OUT, metadata, selected
from audit import rows
from audit15 import screened, key, decisions
from editions import ROOT, pages, clean, valid
from english import normalize
from reader5 import write_banks
from functools import lru_cache

DEST = Path("reports/m17")
COMM = OUT / "community"
REPLACEMENTS = 15


def additions():
    choices = list(csv.reader(open("lexicon/links18.tsv"), delimiter="\t"))
    assert len(choices) == len(dict(choices)) == 67
    index = defaultdict(list)
    rules = decisions()
    for k in ["englishUr", "englishPhrases"]:
        for row in json.loads((ROOT / (k + ".json")).read_text()):
            en, w, p, r = row
            if rules.get(key(row), {}).get("decision") not in ("hold", "context"):
                index[w, en].append((p, r))
    result = {}
    for word, terms in choices:
        assert word not in selected_cached()
        result[word] = []
        for en in terms.split(","):
            ((pos, rev),) = index[word, en]
            result[word].append(
                (en, pos, "https://ur.wiktionary.org/w/index.php?oldid=" + rev)
            )
    return result


@lru_cache(1)
def selected_cached():
    return selected()


def apply(entries):
    selected18 = additions()
    previous = {e["w"]: e for e in entries.values() if e["k"] == "Editorial"}
    assert len(previous.keys() & selected18.keys()) == REPLACEMENTS
    for w, terms in selected18.items():
        if w in previous:
            e = previous[w]
            (s,) = e["s"]
            assert s["m"] == "AI-assisted original"
            words = [t.removeprefix("to ") for t in s["g"].split(", ")]
            for en, p, u in terms:
                assert (
                    en in words
                    and e["p"]
                    == {
                        "فعل متعدی": "verb",
                        "اسم": "noun",
                        "صفت": "adj",
                        "متعلق فعل": "adv",
                    }[p]
                )
        else:
            e = entries["urw18:" + w] = dict(w=w, l="ur", f=[], c=[], r="")
        assert len({p for en, p, u in terms}) == 1
        e.update(
            k="Selected",
            p="English · " + terms[0][1],
            s=[
                dict(g=en, q=[], a=en, t="ur", u=u, i=en, x=[], m="linked label", b="")
                for en, p, u in terms
            ],
        )


def extract(w, t):
    # Take the first gloss and explicit numbered lines only. Keep quotes and verse out.
    section = re.search(r"(?m)^==\s*معانی\s*==\s*$", t)
    proverb = re.match(r"^\s*اردو۔\s*مثل\s*\n", t)
    if not (proverb or section):
        return
    if re.search(r"(?m)^==\s*(فارسی|پنجابی|سندھی|عربی|ہندی)\s*==", t):
        return
    body = t[(proverb or section).end() :].strip()
    for i, line in enumerate(body.splitlines()):
        line = line.strip()
        if line.startswith(("=", "[[Category:", "[[زمرہ:")):
            break
        match = re.match(r"^([0-9۰-۹]+)[۔.]\s*", line)
        if i and not match:
            continue
        gloss = clean(line[match.end() :] if match else line)
        if (
            valid(gloss)
            and 3 <= len(gloss) <= 220
            and re.fullmatch("[ء-ۓ۔،؟ ؛٫.:()!/-]+", gloss)
            and not gloss.endswith(("،", "؛", "/", "("))
            and gloss.count("(") == gloss.count(")")
            and normalize("ur", gloss).strip("۔ ") != w
            and len(re.findall("[ء-غف-يٹ-ۓ]", gloss)) >= 3
        ):
            yield gloss


def mono():
    initial = list(rows(COMM / "Urdu-in-Urdu-1.zip"))
    known = {r[0] for r in initial}
    result = []
    seen = set()
    for raw, t, rev in pages("ur"):
        w = normalize("ur", raw)
        if w in known or not re.fullmatch("[ء-غف-يٹ-ۓ ]+", w):
            continue
        for g in extract(w, t):
            if (w, g) in seen:
                continue
            seen.add((w, g))
            result.append([w, g, raw, rev])
    (DEST / "mono18.json").write_text(json.dumps(result, ensure_ascii=False))
    print(
        "New Urdu definitions",
        len(result),
        "spellings",
        len({r[0] for r in result}),
        flush=True,
    )
    meta = metadata(COMM / "Urdu-in-Urdu-1.zip")
    meta["title"] = "Urdu in Urdu 2 · local pilot"
    write_banks(
        initial
        + [
            [
                w,
                "",
                "ur",
                "",
                0,
                [
                    g,
                    "اردو ویکی لغت",
                    "https://ur.wiktionary.org/w/index.php?oldid=" + rev,
                ],
                -1,
                "",
            ]
            for w, g, a, rev in result
        ],
        meta,
        COMM / "Urdu-in-Urdu-2.zip",
        "2",
    )


def packs():
    changes = additions()
    editorial = OUT / "Urdu-Editorial-7.zip"
    selected1 = COMM / "Urdu-Selected-Links-1.zip"
    kept = []
    links = list(rows(selected1))
    retired = set()
    for row in rows(editorial):
        if row[2] == "non-lemma" and any(t[0] in changes for t in row[5]):
            assert all(t[0] in changes for t in row[5])
            links.append(row)
        elif row[0] in changes:
            assert (
                row[2] != "non-lemma"
                and "AI-assisted editorial definition" in row[5][2]
            )
            retired.add(row[0])
        else:
            kept.append(row)
    assert len(retired) == REPLACEMENTS
    for w, labels in changes.items():
        for en, p, url in labels:
            links.append(
                [
                    w,
                    "",
                    "link",
                    "",
                    0,
                    [en, "Listed by Urdu Wiktionary · English " + p, url],
                    -1,
                    "",
                ]
            )
    meta = metadata(selected1)
    meta.update(
        title="Urdu Selected Links EN 2",
        description="Local pilot. AI-assisted selection and form links. Labels are English Wiktionary headwords from the Urdu edition, not generated translations. English part of speech and revision given for each.",
    )
    write_banks(links, meta, COMM / "Urdu-Selected-Links-2.zip", "2")
    meta = metadata(editorial)
    meta.update(
        title="Urdu Editorial EN 8 · AI-assisted",
        description="Local optional pack. Fifteen entries replaced with sourced English labels in Selected Links 2. Some paraphrases and synonyms omitted.",
    )
    write_banks(kept, meta, OUT / "Urdu-Editorial-8.zip", "8")
    print(
        "Moved",
        len(retired),
        "selected",
        len(changes) + len(selected_cached()),
        "editorial",
        len({r[0] for r in kept if r[2] != "non-lemma"}),
    )


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True, parents=True)
    packs()
    mono()
