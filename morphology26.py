"""Offline hypotheses only. Never use target table cells to choose a rule."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from build import source
from english import normalize
from frequency import TOKEN, NEWS, news
from coverage13 import wikirows

OUT = Path("reports/m26")
IRREGULAR = {
    "ur": {
        "آ": "آیا آئے آئی آئیں",
        "کر": "کیا کیے کی کیں",
        "جا": "گیا گئے گئی گئیں",
        "ہو": "ہوا ہوئے ہوئی ہوئیں",
        "لے": "لیا لیے لی لیں",
        "دے": "دیا دیے دی دیں",
    },
    "hi": {
        "कर": "किया किये की कीं",
        "जा": "गया गए गई गईं",
        "हो": "हुआ हुए हुई हुईं",
        "ले": "लिया लिये ली लीं",
        "दे": "दिया दिये दी दीं",
    },
}
AGREEMENT = (
    "masculine singular",
    "masculine plural",
    "feminine singular",
    "feminine plural",
)


def predict(lang, word, pos, gender=None):
    """Return a grammatical family and a map of feature bundles to surfaces."""
    ur = lang == "ur"
    aa, e, ii = "اےی" if ur else "ाेी"
    vowel_final = word.endswith(tuple("آاوہیےںءؤئ" if ur else "ािीुूृेैोौंँअआइईउऊएऐओऔ"))
    if pos == "noun" and gender in ("f", "m"):
        # Leave variable classes and unhandled loanword endings unassigned.
        if gender == "m" and word.endswith(aa):
            cls, direct, oblique, base = "m-aa", word[:-1] + e, word[:-1] + e, word[:-1]
        elif gender == "f" and word.endswith(ii):
            base = word[:-1] + ("ی" if ur else "िय")
            cls, direct, oblique = "f-ii", base + ("اں" if ur else "ाँ"), word
        elif not vowel_final:
            cls, direct, oblique, base = gender + "-consonant", word, word, word
            # A dependent vowel replaces the final virama on suffixed forms.
            if not ur and word.endswith("्"):
                base = word[:-1]
            if gender == "f":
                direct = base + ("یں" if ur else "ें")
        else:
            return "", {}
        return (
            cls,
            {
                "direct plural": direct,
                "oblique singular": oblique,
                "oblique plural": base + ("وں" if ur else "ों"),
                "vocative plural": base + ("و" if ur else "ो"),
            },
        )
    if pos == "adj" and word.endswith(aa):
        return (
            "adj-aa",
            {
                f"{case} {features}": word[:-1]
                + (e if features.startswith("masculine") else ii)
                for case in ("direct", "oblique")
                for features in AGREEMENT
                if (case, features) != ("direct", AGREEMENT[0])
            },
        )
    if pos == "verb":
        prefix, space, verb = word.rpartition(" ")
        if len(verb) <= 2 or not verb.endswith("نا" if ur else "ना"):
            return "", {}
        stem = verb[:-2]
        start = prefix + space
        habit = "تا تے تی تیں" if ur else "ता ते ती तीं"
        cells = {
            "habitual " + k: start + stem + s for k, s in zip(AGREEMENT, habit.split())
        }
        if stem in IRREGULAR[lang]:
            pp = IRREGULAR[lang][stem].split()
            family = "irregular"
        elif not stem.endswith(tuple("آاوہیےںءؤئ" if ur else "ािीुूृेैोौंँअआइईउऊएऐओऔ")):
            pp = [stem + s for s in ("ا ے ی یں" if ur else "ा े ी ीं").split()]
            family = "regular"
        else:
            return "habitual-only", cells
        cells.update({"perfective " + k: start + s for k, s in zip(AGREEMENT, pp)})
        return family, cells
    return "", {}


def reference(lang, row):
    result = defaultdict(set)
    for f in row.get("forms", []):
        if f.get("source") != (
            "conjugation" if row["pos"] == "verb" else "declension"
        ) or f.get("raw_tags"):
            continue
        tags = set(f.get("tags", []))
        if row["pos"] == "verb":
            tags.discard("direct")
        if row["pos"] == "adj" and "indirect" in tags:
            tags.remove("indirect")
            tags.add("oblique")
        result[frozenset(tags)].add(normalize(lang, f["form"]))
    return result


def partition(lang, word):
    # Group compounds with their final verb. Never split duplicate headwords.
    seed = (lang + "/" + word.split()[-1]).encode()
    return "test" if int(hashlib.sha256(seed).hexdigest(), 16) % 5 == 0 else "dev"


def audit(
    lang, split, *, generator=predict, output=OUT, standardize=normalize, variants=None
):
    stats = defaultdict(Counter)
    reverse = defaultdict(list)
    rows = []
    file = source("kaikki" if lang == "ur" else "hindi", lang + ".jsonl")
    for line, r in enumerate(map(json.loads, file.open()), 1):
        pos = r.get("pos")
        if pos not in ("noun", "adj", "verb") or r.get("lang_code") != lang:
            continue
        word = standardize(lang, r["word"])
        if (
            not word
            or partition(lang, word) != split
            or (" " in word and pos != "verb")
        ):
            continue
        if not all(TOKEN[lang].fullmatch(t) for t in word.split()):
            continue
        if any(s.get("form_of") for s in r.get("senses", [])):
            continue
        heads = [
            h.get("args", {})
            for h in r.get("head_templates", [])
            if h["name"] == lang + "-" + pos
        ]
        if len(heads) != 1:
            continue
        family, predicted = generator(lang, word, pos, heads[0].get("1"))
        extra = variants(lang, word, pos, heads[0].get("1")) if variants else {}
        if not predicted:
            continue
        ref = reference(lang, r)
        for cell, surface in predicted.items():
            group = pos if pos != "verb" else cell.split()[0]
            source_values = ref.get(frozenset(cell.split()))
            status = (
                "missing"
                if not source_values
                else "agree"
                if surface in source_values
                else "conflict"
            )
            stats[group][status] += 1
            if " " in word:
                stats["compound subset"][status] += 1
            if surface == word:
                stats["syncretic subset"][status] += 1
            else:
                stats["changed subset"][status] += 1
            rows.append(
                (
                    line,
                    group,
                    word,
                    pos,
                    family,
                    cell,
                    surface,
                    status,
                    sorted(source_values or []),
                    sorted(extra.get(cell, [])),
                )
            )
            reverse[surface].append((word, pos, cell, status, line))
        # Record alternative plurals separately; they were never predictions.
        if pos == "noun" and heads[0].get("pl"):
            stats["noun"]["with_plural_argument"] += 1

    if not Path(NEWS[lang][0]).exists():
        raise FileNotFoundError(NEWS[lang][0])
    counts, _, types = news(lang)
    changed = {
        surface
        for surface, analyses in reverse.items()
        if " " not in surface and any(surface != a[0] for a in analyses)
    }
    # Local references only, for inspecting context in the pinned UD sentences.
    sentence_ids = defaultdict(list)
    sid = None
    for line in Path(NEWS[lang][0]).open():
        if line.startswith("# sent_id = "):
            sid = line.strip().split(" = ")[1]
        elif line.strip() and not line.startswith("#"):
            fields = line.split("\t")
            if (
                len(fields) != 10
                or not fields[0].isdigit()
                or not TOKEN[lang].fullmatch(fields[1])
            ):
                continue
            token = normalize(lang, fields[1])
            if token not in changed:
                continue
            key = token, normalize(lang, fields[2]), fields[3]
            if sid and len(sentence_ids[key]) < 3 and sid not in sentence_ids[key]:
                sentence_ids[key].append(sid)
    wiki = {w: c for w, c, _, _ in wikirows(lang) if w in changed}

    def tagged(w, lemma, pos):
        return types.get(w, {}).get((lemma, pos.upper()), 0)

    matches = {
        w
        for w in changed
        if any(w != lemma and tagged(w, lemma, pos) for lemma, pos, *_ in reverse[w])
    }
    report = {
        "table": stats,
        "distinct_changed_tokens": len(changed),
        "wiki": len(wiki),
        "news": sum(bool(counts[w]) for w in changed),
        "news_lemma_pos": len(matches),
        "ambiguous_reverse": sum(len({a[0] for a in reverse[w]}) > 1 for w in changed),
    }
    name = output / (lang + "-" + split)
    name.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    name.with_suffix(".reverse.json").write_text(
        json.dumps(reverse, ensure_ascii=False)
    )
    with name.with_suffix(".jsonl").open("w") as f:
        for (
            line,
            group,
            word,
            pos,
            family,
            cell,
            surface,
            status,
            refs,
            alternate,
        ) in rows:
            record = dict(
                line=line,
                group=group,
                lemma=word,
                pos=pos,
                family=family,
                cell=cell,
                prediction=surface,
                status=status,
                reference=refs,
            )
            if alternate:
                record["alternative_candidates"] = alternate
            if word != surface and surface in changed:
                record.update(
                    wiki=wiki.get(surface, 0),
                    news=counts[surface],
                    lemma_pos=tagged(surface, word, pos),
                    ud_ids=sentence_ids.get((surface, word, pos.upper()), []),
                )
            print(json.dumps(record, ensure_ascii=False), file=f)
    print(lang, split, json.dumps(report))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("split", choices=["dev", "test", "both"])
    args = cli.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for language in ("ur", "hi"):
        for part in ["dev", "test"] if args.split == "both" else [args.split]:
            audit(language, part)
