"""Only display complete, internally consistent rows from the actual source table."""
import json, re
from collections import defaultdict, Counter
from pathlib import Path
from build import source
from english import normalize


def grid(l, r):
    w = normalize(l, r["word"])
    ur = l == "ur"
    if not re.fullmatch("[ء-ۓ]+" if ur else "[ऀ-ॣॱ-ॿ]+", w):
        return []
    isverb = r["pos"] == "verb"
    table = "conjugation" if isverb else "declension"
    forms = []
    for f in r.get("forms", []):
        tags = set(f.get("tags", []))
        if (
            f.get("source") != table
            or f.get("raw_tags")
            or any(x.startswith("error") for x in tags)
        ):
            continue
        v = normalize(l, f["form"])
        if re.fullmatch("[ء-ۓ ]+" if ur else "[ऀ-ॣॱ-ॿ ]+", v):
            forms.append((tags, v))
    if not isverb:
        cells = defaultdict(set)
        for tags, v in forms:
            for case in ("direct", "oblique", "vocative"):
                for num in ("singular", "plural"):
                    if tags == {case, num} and " " not in v:
                        cells[case, num].add(v)
        if cells["direct", "singular"] != {w} or any(
            len(vals) > 1 for vals in cells.values()
        ):
            return []
        rows = [
            [
                c.title(),
                *[(next(iter(cells[c, n]), "")) for n in ("singular", "plural")],
            ]
            for c in ("direct", "oblique", "vocative")
        ]
        if not all(a and b for _, a, b in rows):
            return []
        # Common nominal paradigms only. Validate the oblique and vocative pair.
        if (
            not rows[1][2].endswith("وں" if ur else "ों")
            or rows[1][2][:-1] != rows[2][2]
        ):
            return []
        if rows[1][1] not in [w, rows[0][2]]:
            return []
        return [["Declension", "Singular", "Plural", rows]]
    if not w.endswith("نا" if ur else "ना") or len(w) <= 2:
        return []
    stem = w[:-2]
    masc, pl, fem, fpl = ("تا", "تے", "تی", "تیں") if ur else ("ता", "ते", "ती", "तीं")
    aux = ("ہوں", "ہے", "ہو", "ہیں") if ur else ("हूँ", "है", "हो", "हैं")
    subjects = (
        ("میں", "وہ / تو", "تم", "ہم / آپ / وہ")
        if ur
        else ("मैं", "वह / तू", "तुम", "हम / आप / वे")
    )
    result = []
    rows = []
    for i, ending in enumerate(aux):
        row = [subjects[i]]
        for gender, suffix in [("masculine", masc if i < 2 else pl), ("feminine", fem)]:
            expected = stem + suffix + " " + ending
            found = {
                v
                for tags, v in forms
                if "present" in tags
                and tags & {"indicative", "habitual"}
                and not tags & {"subjunctive", "counterfactual", "past", "imperative"}
                and (
                    not tags & {"masculine", "feminine"}
                    or tags & {"masculine", "feminine"} == {gender}
                )
                and v == expected
            }
            if found:
                row.append(found.pop())
        if len(row) == 3:
            rows.append(row)
    if rows:
        result.append(["Present habitual", "Masculine", "Feminine", rows])
    rows = []
    for kind in ("habitual", "perfective"):
        for gender in ("masculine", "feminine"):
            row = [kind.title() + " · " + gender]
            for num in ("singular", "plural"):
                found = {
                    v
                    for tags, v in forms
                    if tags - {"direct"} == {gender, num, kind} and " " not in v
                }
                if len(found) != 1:
                    break
                value = found.pop()
                if (
                    kind == "habitual"
                    and value
                    != stem
                    + {
                        ("masculine", "singular"): masc,
                        ("masculine", "plural"): pl,
                        ("feminine", "singular"): fem,
                        ("feminine", "plural"): fpl,
                    }[gender, num]
                ):
                    break
                row.append(value)
            if len(row) == 3:
                rows.append(row)
    if rows:
        result.append(["Participles", "Singular", "Plural", rows])
    return result


def extract(l):
    path = source("kaikki" if l == "ur" else "hindi", l + ".jsonl")
    tables = {}
    for r in map(json.loads, path.open()):
        if r.get("lang_code") != l or r.get("pos") not in ("noun", "verb"):
            continue
        groups = grid(l, r)
        if not groups:
            continue
        for s in r.get("senses", []):
            if s.get("id"):
                tables[s["id"]] = groups
    return tables


def attach(entries, tables):
    counts = Counter()
    for e in entries.values():
        if e["k"] not in ("Reader", "Hindi"):
            continue
        hits = [tables[s["i"]] for s in e["s"] if s["t"] == e["l"] and s["i"] in tables]
        if hits and all(x == hits[0] for x in hits):
            e["grid"] = hits[0]
            counts.update((e["l"], g[0]) for g in hits[0])
    return counts


if __name__ == "__main__":
    for l in ("ur", "hi"):
        tab = extract(l)
        print(l, len(tab))
        for word in ("کرنا", "پڑھنا", "کتاب", "किताब", "पढ़ना", "करना"):
            print(
                word,
                str(
                    next(
                        (v for k, v in tab.items() if k.startswith("en-" + word + "-")),
                        None,
                    )
                )[:360],
            )
