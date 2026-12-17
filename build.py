"""Build local Urdu dictionaries from pinned extracts and reviewed annotations. Source archives stay local."""
import modern
import hashlib, json, re, subprocess, sys, tomllib, unicodedata, zipfile
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

sources = tomllib.loads(Path("SOURCES.toml").read_text())


def source(key, filename):
    path = Path("raw", filename)
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        subprocess.run(
            ["curl", "-fLsS", sources[key]["url"], "-o", str(path)], check=True
        )
    if hashlib.sha256(path.read_bytes()).hexdigest() != sources[key]["version"]:
        raise ValueError(
            f"{path} changed. Review snapshot and update manifest explicitly."
        )
    return path


def normalize(s):
    s = re.sub(
        "[\ufb50-\ufdff\ufe70-\ufefc]", lambda m: unicodedata.normalize("NFKC", m[0]), s
    )
    stripped = re.sub("[ـ\u064b-\u0652\u200b-\u200f\ufeff]", "", s)
    return unicodedata.normalize("NFC", stripped).translate(str.maketrans("كيه", "کیہ"))


def table_forms(word, pos, forms, v2=True):
    """Yield table spellings and grammatical labels, including source-listed plurals."""
    for f in forms:
        info = f.get("tags", [])
        surface = normalize(f["form"])
        formal_plural = (
            v2
            and pos == "noun"
            and "plural" in info
            and "canonical" not in info
            and not f.get("source")
        )
        if not formal_plural and (
            not info or f.get("source") not in ("declension", "conjugation")
        ):
            continue
        if not re.fullmatch("[ء-غف-يٹ-ۓ]+(?: [ء-غف-يٹ-ۓ]+)*", surface):
            continue
        if pos == "verb" and surface in "میں تو وہ ہم تم آپ یہ".split():
            continue
        for spelling in sorted({surface, f["form"]}):
            if spelling != word:
                yield spelling, " ".join(info)


def build():
    v2 = "--v1" not in sys.argv
    v3 = v2 and "--v2" not in sys.argv
    meta = sources["kaikki"]
    if "--public" in sys.argv:
        raise SystemExit(
            "Release blocked pending source and attribution review. Local builds only."
        )
    records, tags, links, seen = [], set(), defaultdict(set), set()
    pointers = {}
    preference = (
        {(r["surface"], r["pos"]): int(r["score"]) for r in modern.table("preferences")}
        if v3
        else {}
    )
    posmap = dict(noun="n", verb="v", adj="adj")
    for row in map(json.loads, source("kaikki", "ur.jsonl").open()):
        word, pos = row["word"], row["pos"]
        if row["lang_code"] != "ur" or not re.search("[ء-ۿ]", word):
            continue
        forms = row.get("forms", [])
        if (
            v3
            and pos != "verb"
            and any(h.get("name") == "ur-verb" for h in row.get("head_templates", []))
            and any(f.get("source") == "conjugation" for f in forms)
        ):
            pos = "verb"
        roman = next(
            (f["form"] for f in forms if "romanization" in f.get("tags", [])), ""
        )
        canonical = next(
            (f["form"] for f in forms if "canonical" in f.get("tags", [])), word
        )
        senses = []
        for sense in row["senses"]:
            for target in sense.get("form_of", []):
                links[word, normalize(target["word"]), pos].add("form of")
            if not sense.get("glosses"):
                continue
            label = ", ".join(sense.get("tags", []))
            gloss = ("(" + label + ") " if label else "") + " › ".join(sense["glosses"])
            if gloss not in senses:
                senses.append(gloss)
        if not senses:
            continue
        gender = sorted(
            {
                t
                for f in forms
                if "canonical" in f.get("tags", [])
                for t in f["tags"]
                if t in ("masculine", "feminine")
            }
        )
        key = word, pos, canonical, roman, tuple(gender), tuple(senses)
        if key in seen:
            continue
        seen.add(key)
        tags.add(pos)
        url = "https://en.wiktionary.org/wiki/" + quote(word) + "#Urdu"
        credit = {
            "type": "structured-content",
            "content": {"tag": "a", "href": url, "content": "Wiktionary ↗"},
        }
        heading = " · ".join(filter(None, [canonical, roman, ", ".join(gender)]))
        if all(s.get("form_of") for s in row["senses"]):
            pointers[len(records)] = {
                (normalize(t["word"]), pos) for s in row["senses"] for t in s["form_of"]
            }
        # A table supports a productive analysis more strongly than a bare
        # homograph. Yomitan considers scores only after exactness and depth.
        score = 0
        if v3:
            if any(f.get("source") == "declension" for f in forms):
                score = 1
            if pos == "verb" and word.endswith("نا"):
                score = 2
            score = preference.get((word, pos), score)
            if word == "بڑا" and pos == "adj":
                senses.append("elder, older (of a sibling) · Urdu Reader editorial")
        records.append(
            [
                word,
                "",
                pos,
                posmap.get(pos, ""),
                score,
                [heading, *senses, credit],
                -1,
                "",
            ]
        )
        if normalize(word) != word:
            links[normalize(word), word, pos].add("spelling")
        for spelling, label in table_forms(word, pos, forms, v2):
            links[spelling, word, pos].add(label)
    if v3:
        existing = {(r[0], r[2]) for r in records}
        for word, pos, glosses in modern.additions(
            source("hindi", "hi.jsonl"), normalize
        ):
            if (word, pos) in existing:
                raise ValueError(f"Unexpected collision: {word}/{pos}")
            tags.add(pos)
            records.append([word, "", pos, posmap.get(pos, ""), 0, glosses, -1, ""])
        for t in modern.table("forms"):
            links[t["surface"], t["lemma"], t["pos"]].add(t["analysis"])
        # Two source articles consist entirely of plural references. Keep
        # both readings of ممالک and fail if their destinations disappear.
        for i, r in enumerate(records):
            if r[2] == "noun" and r[0] in ("ممالک", "انتخابات"):
                if not all("plural of " in g for g in r[5][1:-1]):
                    raise ValueError(r[0])
                targets = ["ملک", "مملکت"] if r[0] == "ممالک" else ["انتخاب"]
                pointers[i] = {(target, "noun") for target in targets}
                if not all((r[0], target, "noun") in links for target in targets):
                    raise ValueError(r[0])
    # Plain form-of articles would otherwise outrank the actual gloss.
    lemmas = {(r[0], r[2]) for i, r in enumerate(records) if i not in pointers}
    if v3:
        for t in modern.table("forms"):
            if (t["lemma"], t["pos"]) not in lemmas:
                raise ValueError(t)
    records = [
        r
        for i, r in enumerate(records)
        if i not in pointers
        or not all(target in lemmas and target[0] != r[0] for target in pointers[i])
    ]
    print(
        "lexical records",
        len(records),
        "unique keys",
        len({r[0] for r in records}),
        Counter(r[2] for r in records),
    )
    by_surface = defaultdict(list)
    for (surface, target, pos), labels in sorted(links.items()):
        if surface == target or (target, pos) not in lemmas or not surface:
            continue
        if v3:
            # Preserve genuinely ambiguous subjunctives, even where the
            # extractor flags a malformed column heading.
            labels = {x.replace("error-unrecognized-form ", "") for x in labels}
        item = [target, [" / ".join(sorted(labels))]]
        if item not in by_surface[surface]:
            by_surface[surface].append(item)
    print("linked keys", len(by_surface), "links", sum(map(len, by_surface.values())))
    records.extend(
        [s, "", "non-lemma", "", 0, refs, -1, ""] for s, refs in by_surface.items()
    )
    print("total", len(records), "unique", len({r[0] for r in records}))
    index = dict(
        title="Urdu Reader EN 2" if v2 else "Urdu Reader EN",
        format=3,
        revision=meta["version"][:12] + (".2" if v2 else ""),
        sourceLanguage="ur",
        targetLanguage="en",
        author=meta["author"],
        url="https://kaikki.org/dictionary/Urdu/",
        attribution=meta["author"]
        + ". Adapted glosses and normalized inflection tables. CC BY-SA 4.0 "
        + meta["license_url"],
        description="Local experiment. Entry links lead to contributors via page history. SHA256 "
        + meta["version"],
    )
    if v3:
        index.update(
            title="Urdu Reader EN 3",
            revision=meta["version"][:12] + ".3",
            description=index["description"]
            + " · Includes editorial glosses and selected Hindi senses via Kaikki "
            + sources["hindi"]["version"],
            attribution=index["attribution"]
            + " · Hindi articles adapted with reviewed POS and gloss edits. See article links for contributors. Editorial additions by Urdu Reader (AI-assisted, speaker review pending).",
        )
    Path("artifacts").mkdir(exist_ok=True)
    archive = "artifacts/Urdu-Reader-2.zip" if v2 else "artifacts/Urdu-Reader.zip"
    if v3:
        archive = "artifacts/Urdu-Reader-3.zip"
    with zipfile.ZipFile(archive, "w") as z:

        def write(name, data):
            z.writestr(
                zipfile.ZipInfo(name),
                json.dumps(data, ensure_ascii=False, separators=(",", ":")),
                compress_type=8,
            )

        write("index.json", index)
        write(
            "tag_bank_1.json",
            [[p, "partOfSpeech", 0, p, 0] for p in sorted(tags | {"non-lemma"})],
        )
        for i in range(0, len(records), 5000):
            write(f"term_bank_{i//5000+1}.json", records[i : i + 5000])
    subprocess.run(["node", "validate.cjs", archive], check=True)


if __name__ == "__main__":
    build()
