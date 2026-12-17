"""Optional cross-script search keys, built from pinned Wiktionary articles."""
import json, re
from collections import defaultdict
from pathlib import Path
import audit, build, hindi, modern, reader5
from lexical import Lexicon

DIR = Path("reports/extended")
NAME = {"hi": "Hindi", "ur": "Urdu"}
BASE = {"hi": [hindi.ZIP], "ur": [reader5.archive(p) for p in reader5.NAMES]}
NORM = {"hi": hindi.normalize, "ur": build.normalize}
SCRIPT = {"hi": hindi.TERM, "ur": reader5.SCRIPT}
POS = {"noun", "verb", "adj", "adv"}
C = dict(
    zip(
        "k kh g gh c ch j jh ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h q x ġ z f ṛ ṛh ṅ ñ".split(),
        zip(
            "क ख ग घ च छ ज झ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह क़ ख़ ग़ ज़ फ़ ड़ ढ़ ङ ञ".split(),
            "ک کھ گ گھ چ چھ ج جھ ٹ ٹھ ڈ ڈھ ن ت تھ د دھ ن پ پھ ب بھ م ی ر ل و ش ش س ہ ق خ غ ز ف ڑ ڑھ ن ن".split(),
            strict=True,
        ),
        strict=True,
    )
)
V = dict(
    zip(
        "a ā i ī u ū e ai o au".split(),
        zip(
            "अआइईउऊएऐओऔ",
            ["", *"ािीुूेैोौ"],
            ["ا", "آ", "ا", "ای", "ا", "او", "اے", "اے", "او", "او"],
            ["", "ا", "", "ی", "", "و", "ی", "ی", "و", "و"],
            strict=True,
        ),
        strict=True,
    )
)
TOKEN = re.compile("|".join(sorted([*C, *V], key=len, reverse=True)))


def convert(roman, target):
    """Read the article's transliteration. Never guess a missing short vowel."""
    tokens = TOKEN.findall(roman)
    if not tokens or "".join(tokens) != roman:
        return None
    out = ""
    for i, t in enumerate(tokens):
        prev = tokens[i - 1] if i else None
        if t in V and prev in V:
            return None
        if target == "hi":
            if t in V:
                out += V[t][int(bool(i))]
            elif t in {"ṅ", "ñ"}:
                return None
            else:
                out += ("्" if prev in C else "") + C[t][0]
        elif t in V:
            if i and i == len(tokens) - 1 and t == "a":
                return None
            out += (
                "ے"
                if i and i == len(tokens) - 1 and t in {"e", "ai"}
                else V[t][3 if i else 2]
            )
        elif prev != t:
            out += C[t][1]
    return NORM[target](out)


def eligible(t, dst):
    tokens = TOKEN.findall(t)
    if dst == "hi":
        return not t.endswith("a") and all(
            a not in C or b not in C for a, b in zip(tokens, tokens[1:])
        )
    return (
        not re.search("^(?:ai|au|e|o)|[qzxġf]|[iu]$|([a-z])\\1", t)
        and "h" not in tokens
        and (not t.endswith("ā") or t.endswith("nā"))
    )


def archive(lang):
    return Path(f"artifacts/Hindustani-Extended-{NAME[lang]}-1.zip")


def collect(src, dst):
    protected = {NORM[dst](r[0]) for path in BASE[dst] for r in audit.rows(path)}
    if dst == "ur":
        protected.update(r["surface"] for r in modern.table("holds"))
    raw = build.source("kaikki" if src == "ur" else "hindi", src + ".jsonl")
    claims = defaultdict(set)
    proposals = []
    pairs = set()
    explicit_words = set()
    # Reserve even articles which the core rejected (e.g. missing English text).
    protected.update(
        NORM[dst](r["word"])
        for r in map(
            json.loads,
            build.source("kaikki" if dst == "ur" else "hindi", dst + ".jsonl").open(),
        )
        if r["lang_code"] == dst
    )
    for r in map(json.loads, raw.open()):
        w = NORM[src](r["word"])
        if r["lang_code"] != src:
            continue

        def forms(tag):
            return {f["form"] for f in r.get("forms", []) if tag in f.get("tags", [])}

        literal = {
            NORM[dst](s.strip())
            for h in r.get("head_templates", [])
            for k, v in h.get("args", {}).items()
            if re.fullmatch(dst + r"[0-9]*", k)
            for s in re.split("[,،]", v)
        }
        if literal:
            explicit_words.add(w)
        tagged = {NORM[dst](s) for s in forms(NAME[dst])}
        for key in literal | tagged:
            claims[key].add(w)
        readings = forms("romanization")
        if (
            r["pos"] not in POS
            or not SCRIPT[src].fullmatch(w)
            or re.search("[ -]", w)
            or len(readings) != 1
        ):
            continue
        roman = readings.pop()
        guess = convert(roman, dst)
        if literal:
            if len(literal) != 1 or literal != tagged:
                continue
            key = next(iter(literal))
            if not SCRIPT[dst].fullmatch(key) or re.search("[ -]", key):
                continue
            pairs.add((w, roman, key, guess))
            method = "Explicit"
        else:
            if not guess or (tagged and tagged != {guess}):
                continue
            key = guess
            method = "Generated"
            claims[key].add(w)
        if (
            key in protected
            or len(key) < 4
            or len(roman) < 5
            or not SCRIPT[dst].fullmatch(key)
        ):
            continue
        # Reader 5 already adjudicates explicit Hindi-to-Urdu pairs.
        if dst == "ur" and literal:
            continue
        senses = [
            reader5.wiktionary(
                r,
                s,
                r["word"],
                f"{method} {NAME[dst]} via {dst+' parameter' if literal else roman}",
            )
            for s in r["senses"]
            if s.get("glosses") and not (s.get("form_of") or s.get("alt_of"))
        ]
        if senses:
            proposals.append((key, w, roman, method, r["pos"], senses))
    print(
        dst,
        "benchmark",
        len(pairs),
        "attempted",
        sum(bool(g) for _, _, _, g in pairs),
        "exact",
        sum(k == g for _, _, k, g in pairs),
    )
    (DIR / f"{dst}-benchmark.json").write_text(
        json.dumps(sorted(pairs), ensure_ascii=False)
    )
    sample = [
        (k, g)
        for _, t, k, g in pairs
        if g and len(g) >= 4 and len(t) >= 5 and eligible(t, dst)
    ]
    print("filtered exact", sum(k == g for k, g in sample), "of", len(sample))
    variants = defaultdict(set)
    for k, w, t, m, *_ in proposals:
        variants[k].add((w, t, m))
    kept = [p for p in proposals if len(claims[p[0]]) == len(variants[p[0]]) == 1]
    print(dst, "collision exclusions", len(variants) - len({p[0] for p in kept}))
    return [
        p
        for p in kept
        if p[3] == "Explicit" or (p[1] not in explicit_words and eligible(p[2], dst))
    ]


def export(dst, items):
    lex = Lexicon()
    methods = defaultdict(set)
    for k, w, t, m, pos, senses in items:
        methods[m].add(k)
        heading = f"{m} {NAME[dst]} spelling · {w} · {t}"
        entry = lex.entry(dst, k, pos, heading, [w, senses[0].source_id], score=-10)
        for sense in senses:
            entry.add(sense)
    print({m: len(v) for m, v in methods.items()})
    pack = "Extended" + NAME[dst]
    stats = reader5.inventory(pack, lex, DIR)
    meta = dict(
        title=f"Hindustani Extended · {NAME[dst]} lookup 1",
        format=3,
        sourceLanguage=dst,
        targetLanguage="en",
        author="Urdu Reader contributors",
        url="https://en.wiktionary.org/",
        description="Optional cross-script matches. Generated spellings are unverified. English senses refer to the original linked article.",
        attribution="English Wiktionary contributors via Kaikki / Wiktextract. See article links and histories. Selected senses, formatting, normalized and generated search spellings. CC BY-SA 4.0 "
        + build.sources["kaikki"]["license_url"],
    )
    reader5.write_pack(
        pack, lex, reader5.render("Reader", lex), stats, meta, archive(dst), "1"
    )


if __name__ == "__main__":
    DIR.mkdir(exist_ok=True, parents=True)
    from integration import run_test

    candidates = {dst: collect(src, dst) for src, dst in [("hi", "ur"), ("ur", "hi")]}

    def query(items):
        (DIR / "queries.json").write_text(
            json.dumps(
                {lang: sorted({p[0] for p in values}) for lang, values in items.items()}
            )
        )

    query(candidates)
    bases = [
        (lang + str(i), path)
        for lang, paths in BASE.items()
        for i, path in enumerate(paths)
    ]
    run_test("lookup-extended.mjs", bases)
    hits = json.loads((DIR / "protected.json").read_text())
    for lang, items in candidates.items():
        blocked = set(hits[lang])
        print(lang, "native exclusions", len(blocked))
        candidates[lang] = [p for p in items if p[0] not in blocked]
        export(lang, candidates[lang])
    query(candidates)
    run_test("lookup-extended.mjs", bases + [(lang, archive(lang)) for lang in NAME])
