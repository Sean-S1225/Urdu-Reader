"""Audit every sourced Hindi/Urdu form record, including tables Lafz withholds."""
from collections import Counter, defaultdict
from functools import lru_cache
import csv
import itertools
import json
import re
import unicodedata as ud
from pathlib import Path
from build import source
from english import normalize
from check14 import payload
from morphology26 import predict, reference, TOKEN
import paradigms

OUT = Path("reports/m31")
UR = dict(
    zip(
        "بپتٹثجچحخدڈذرڑزژسشصضطظغفقکگلنمہھ",
        "bpttsjchxddzrrzzsssztzgfqkglnmhh",
        strict=True,
    )
)
HI = dict(
    zip(
        "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
        "kkggnccjjnttddnttddnppbbmyrlvssshl",
        strict=True,
    )
)
HI.update(
    {
        "क़": "q",
        "ख़": "x",
        "ग़": "g",
        "ज़": "z",
        "ड़": "r",
        "ढ़": "r",
        "फ़": "f",
        "ऋ": "r",
        "ृ": "r",
        "ः": "h",
        "य़": "y",
    }
)


def clean(l, w):
    return (
        normalize(l, ud.normalize("NFC", w))
        .replace("\u200c", "")
        .replace("\u200d", "")
        .strip()
    )


@lru_cache(None)
def skeleton(l, w, roman=False):
    # Conservative comparison. Ignore vowels, nasal assimilation and gemination.
    if roman:
        s = ud.normalize(
            "NFD",
            w.lower()
            .replace("ḳh", "x")
            .replace("ṅ", "")
            .replace("ñ", "")
            .replace("č", "c")
            .replace("ġ", "g"),
        )
        s = "".join(ch for ch in s if "a" <= ch <= "z").replace("ch", "c")
    else:
        table = UR if l == "ur" else HI
        s = "".join(table.get(x, "") for x in re.findall(".़?", clean(l, w)))
    if l == "ur":
        s = re.sub("[vywh]", "", s)
    else:
        s = s.replace("h", "").replace("w", "v")
    return re.sub(r"(.)\1+", r"\1", re.sub("[aeiou]", "", s))


def compatible(l, v, rom):
    a, b = skeleton(l, v), skeleton(l, rom, True)
    if a == b:
        return True
    if l == "hi":
        if "ं" in v or "ँ" in v or "ञ" in v or "ङ" in v:
            a, b = [s.replace("n", "").replace("m", "") for s in (a, b)]
        a, b = [re.sub(r"(.)\1+", r"\1", s) for s in (a, b)]
        a, b = [s.translate(str.maketrans("zfxq", "jpkk")) for s in (a, b)]

    elif any(c in ud.normalize("NFD", rom) for c in ("̃", "͠", "̇")) or "ñ" in rom:
        a, b = [re.sub(r"(.)\1+", r"\1", s.replace("n", "")) for s in (a, b)]
    return a == b


def issues(l, w, v, rom, tags, pos):
    if "{{{" in v + rom:
        yield "template"
    if "-" == v or not v:
        return
    if (
        tags == {"direct", "singular"}
        or tags in ({"infinitive"}, {"direct", "infinitive"})
        and pos == "verb"
        or tags == {"direct", "singular", "masculine"}
        and pos == "adj"
    ):
        if v != w:
            yield "head"
    if re.search("्[ािीुूेैोौ]|[ािीुूेैोौ][ािीुूेैोौ]|اا|یی", v):
        yield "sequence"
    if rom and "{{" not in rom:
        if not compatible(l, v, rom):
            yield "consonant"
        if l == "hi":
            # Vowel-bearing graphemes compared independently of schwa deletion.
            vowels = "आाइिईीउुऊूएेऐैओोऔौ"
            a = "".join(dict(zip(vowels, "āāiiīīuuūūeeEEooOO")).get(x, "") for x in v)
            b = re.sub(
                "[^āiīuūeEoO]",
                "",
                ud.normalize("NFC", rom)
                .replace("͠", "")
                .replace("ai", "E")
                .replace("au", "O")
                .translate(str.maketrans("ẽõĩũ", "eoiu")),
            )
            if a != b:
                yield "vowel"
        elif "ا" in v and "ā" not in rom and "ا" in v.strip("ا") and "اء" not in v:
            yield "vowel"
    if pos == "noun" and "plural" in tags:
        if "oblique" in tags and not v.endswith(("ों", "ओं", "وں", "ؤں")):
            yield "oblique"
        if "vocative" in tags and not v.endswith(("ो", "ओ", "و", "ؤ")):
            yield "vocative"
    if (
        pos == "verb"
        and "habitual" in tags
        and not tags & {"past", "perfective"}
        and w.endswith(("ना", "نا"))
        and not v.startswith(w[:-2])
    ):
        yield "habitual"
    if (
        re.match("[ء-ۓऀ-ॿ]", v)
        and "person" not in ",".join(tags)
        and pos in ("noun", "verb", "adj", "name")
        and len(w) > 3
        and v[:1] != w[:1]
    ):
        yield "initial"


META = {"class", "table-tags", "inflection-template"}


def separate_readings(forms):
    # Some extracts put spelling alternatives in one block, then readings in the same order.
    result = {}
    for _, group in itertools.groupby(
        enumerate(forms),
        lambda pair: (pair[1]["source"], tuple(pair[1].get("tags", []))),
    ):
        batch = list(group)
        if not len(batch) % 2 and all(not f.get("roman") for _, f in batch):
            n = len(batch) // 2
            if all(
                re.fullmatch("[ء-ۓऀ-ॿ ‌‍-]+", f["form"]) for _, f in batch[:n]
            ) and all(
                re.fullmatch("[a-zA-ZḀ-ỿÀ-ſā-ž̀-ͯ .-]+", f["form"])
                for _, f in batch[n:]
            ):
                for (i, _), (_, f) in zip(batch[:n], batch[n:]):
                    result[i] = f["form"]
    return result


def gender_conflict(r):
    labels = {
        h.get("args", {}).get("1")
        for h in r.get("head_templates", [])
        if h["name"] == "ur-noun"
    }
    templates = {
        f["form"]
        for f in r.get("forms", [])
        if "inflection-template" in f.get("tags", [])
        and re.fullmatch("ur-noun-.+-[mf]", f["form"])
    }
    if (
        labels in ({"m"}, {"f"})
        and templates
        and not labels.intersection(x[-1] for x in templates)
    ):
        return next(iter(labels)), sorted(templates)


def rule_checks(l, r, w):
    """Compare only rules with an unambiguous class input, ignoring blank reference cells."""
    pos = r["pos"]
    if (
        pos not in ("noun", "adj", "verb")
        or not w
        or (" " in w and pos != "verb")
        or any(s.get("form_of") for s in r.get("senses", []))
    ):
        return
    if not all(TOKEN[l].fullmatch(t) for t in w.split()):
        return
    heads = [
        h.get("args", {})
        for h in r.get("head_templates", [])
        if h["name"] == l + "-" + pos
    ]
    if len(heads) != 1:
        return
    family, predicted = predict(l, w, pos, heads[0].get("1"))
    if not predicted:
        return
    refs = reference(l, r)
    for cell, v in predicted.items():
        found = refs.get(frozenset(cell.split()))
        if found:
            yield family, cell, v, found


def audit(l, entries):
    path = source("kaikki" if l == "ur" else "hindi", l + ".jsonl")
    out = OUT / (l + ".tsv")
    counts = Counter()
    missing_grid = Counter()
    flags = defaultdict(set)
    verified = set()
    with out.open("w") as d, (OUT / (l + "-rules.tsv")).open("w") as rules:
        rule = csv.writer(rules, delimiter="\t")
        rule.writerow("line word family cell prediction reference grid".split())
        wr = csv.writer(d, delimiter="\t")
        wr.writerow(
            "line word pos family index tags spelling roman flags grid alias".split()
        )
        for i, r in enumerate(map(json.loads, path.open()), 1):
            if r.get("lang_code") != l:
                continue
            forms = [
                f
                for f in r.get("forms", [])
                if f.get("source") and not META.intersection(f.get("tags", []))
            ]
            if not forms:
                continue
            w = clean(l, r["word"])
            pos = r["pos"]
            counts["entries"] += 1
            counts["markers"] += sum(
                "table-tags" in f.get("tags", []) for f in r["forms"]
            )
            counts["families"] += len(set(f["source"] for f in forms))
            counts["rows"] += len(forms)
            matches = [
                e
                for sense in r.get("senses", [])
                for e in entries.get(sense.get("id"), [])
            ]
            grid = {
                clean(l, v)
                for e in matches
                for g in e.get("grid", [])
                for row in g[3]
                for v in row[1:]
            }
            aliases = {clean(l, v) for e in matches for v, _ in e["f"]}
            for family, cell, v, found in rule_checks(l, r, w):
                counts["comparable"] += 1
                if v not in found:
                    counts["conflict"] += 1
                    rule.writerow(
                        [
                            i,
                            w,
                            family,
                            cell,
                            v,
                            " / ".join(sorted(found)),
                            int(bool(grid & found)),
                        ]
                    )
            gender = gender_conflict(r) if l == "ur" else None
            if gender:
                counts["gender_conflicts"] += 1
                rule.writerow(
                    [
                        i,
                        w,
                        "template",
                        "gender",
                        gender[0],
                        " / ".join(gender[1]),
                        int(bool(grid)),
                    ]
                )
            readings = separate_readings(forms)
            by_spelling = defaultdict(set)
            paired = False
            for j, f in enumerate(forms):
                v = f["form"]
                rom = f.get("roman", "")
                t = set(f.get("tags", []))
                if not rom:
                    m = re.fullmatch(r"([^()]+?) \(([^()]+)\)", v)
                    if m:
                        v, rom = m.groups()
                    elif not re.search("[ء-ۓऀ-ॿ]", v):
                        counts["standalone_or_other"] += 1
                        continue
                    elif j in readings:
                        rom = readings[j]
                        counts["block"] += 1
                    elif not t:
                        counts["untagged"] += 1
                        continue
                v = clean(l, v)
                counts[
                    "paired"
                    if rom and "{{" not in rom
                    else "broken"
                    if "{{" in rom
                    else "missing"
                ] += 1
                paired |= bool(rom and "{{" not in rom)
                reasons = set(issues(l, w, v, rom, t, pos))
                if rom and "{{" not in rom:
                    by_spelling[v].add(rom)
                if not rom:
                    reasons.add("unpaired")
                if "*" in v:
                    reasons.add("star")
                if not reasons:
                    continue
                for problem in reasons:
                    flags[problem].add(i)
                wr.writerow(
                    [
                        i,
                        w,
                        pos,
                        f["source"],
                        j,
                        ",".join(sorted(t)),
                        v,
                        rom,
                        ",".join(sorted(reasons)),
                        int(v in grid),
                        int(v in aliases),
                    ]
                )
            counts["tables_with_pair"] += paired
            if grid:
                expected = paradigms.grid(l, r)
                for e in matches:
                    if id(e) in verified or not expected or e.get("grid") != expected:
                        continue
                    verified.add(id(e))
                    counts["grids"] += len(expected)
                    for title, _, _, rows in expected:
                        for label, *values in rows:
                            for value in values:
                                counts["cells"] += 1
                                if by_spelling[clean(l, value)]:
                                    counts["reading_available"] += 1
                                else:
                                    missing_grid[w, value] += 1
    current = {
        id(e) for es in entries.values() for e in es if e["l"] == l and e.get("grid")
    }
    assert current == verified, len(current - verified)
    assert counts["rows"] == sum(
        counts[x]
        for x in ("paired", "broken", "missing", "untagged", "standalone_or_other")
    )
    print("Grid readings unavailable", missing_grid)
    print(l, counts, {k: len(v) for k, v in flags.items()})
    counts["flagged_entries"] = len(set().union(*flags.values()))
    return counts


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    entries = defaultdict(list)
    public = payload("Lafz-web-preview.html")["entries"]

    def grids(es):
        return sorted(
            (e["k"], e["w"], json.dumps(e["grid"])) for e in es if e.get("grid")
        )

    assert grids(public) == grids(payload("Lafz.html")["entries"])
    for e in public:
        if e["k"] in ("Reader", "Hindi"):
            for s in e["s"]:
                entries[s["i"]].append(e)
    totals = {l: audit(l, entries) for l in ["ur", "hi"]}
    (OUT / "summary.json").write_text(json.dumps(totals, indent=2))
