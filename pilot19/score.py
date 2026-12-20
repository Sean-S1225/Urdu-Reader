"""Full-field scoring. A and B are alternative provisional readings, never gold."""
from collections import Counter
from pathlib import Path
import json, re, sys, unicodedata as ud
from sample import OUT, save, LIMIT

FIELDS = ["origin", "ur", "hi", "roman", "tail"]
BLANK = [-1, "", "", "", "", "", ""]


def read(file):
    return json.loads((OUT / (file + ".json")).read_text())


def strict(s):
    return ud.normalize("NFC", s.strip())


def key(s, field):
    s = ud.normalize("NFKC", s).casefold()
    if field == "ur":
        s = s.translate(str.maketrans("يكه", "یکہ"))
        s = re.sub("[\u0640\u064b-\u065f\u0670\u200c\u200d]", "", s)
    if field == "hi":
        s = re.sub("[\u093c\u200c\u200d]", "", ud.normalize("NFD", s))
    if field == "roman":
        s = "".join(c for c in ud.normalize("NFD", s) if not ud.combining(c))
    return "".join(s.split())


def editops(a, b):
    """Global Levenshtein traceback. Ties prefer diagonal then deletion."""
    n = len(b)
    last = list(range(n + 1))
    ptr = [bytearray([2]) * (n + 1)]
    for i, u in enumerate(a, 1):
        row = [i]
        p = bytearray([1])
        for j, v in enumerate(b, 1):
            s = last[j - 1] + (u != v)
            d = last[j] + 1
            t = row[-1] + 1
            best = min(s, d, t)
            p.append(0 if best == s else 1 if best == d else 2)
            row.append(best)
        ptr.append(p)
        last = row
    i, j = len(a), n
    out = Counter()
    while i or j:
        k = ptr[i][j]
        if k == 0:
            out["sub"] += int(a[i - 1] != b[j - 1])
        else:
            out["del" if k == 1 else "ins"] += 1
        i -= int(k != 2)
        j -= int(k != 1)
    return out


def align(a, b):
    # Geometry only, no matching by predicted string. Origin marks are ~100px apart.
    remain = list(b)
    for row in a:
        r = min(remain, key=lambda el: abs(el[0] - row[0]), default=BLANK)
        if r is BLANK or abs(r[0] - row[0]) > 32:
            r = BLANK
        else:
            remain.remove(r)
        yield row, r
    for r in remain:
        yield BLANK, r


def exact(a, b):
    return strict(a) == strict(b) and "�" not in a + b


def page(a, b):
    out = Counter(entries=len(a), pred=len(b))
    for ref, hyp in align(a, b):
        found = ref is not BLANK and hyp is not BLANK
        out["start"] += found
        out["miss"] += hyp is BLANK
        out["extra"] += ref is BLANK
        out["notes"] += bool(hyp[-1])
        out["unknown"] += sum(s.count("�") for s in hyp[1:6])
        complete = found
        for f, u, v in zip(FIELDS, ref[1:6], hyp[1:6]):
            complete &= exact(u, v)
            out[f + "_absent_fp"] += int(not u and bool(v))
            out[f + "_blank"] += int(bool(u) and not v)
            out[f + "_n"] += bool(u)
            out[f] += int(found and u != "" and exact(u, v))
            out[f + "_key"] += int(
                found
                and bool(key(u, f))
                and "�" not in u + v
                and key(u, f) == key(v, f)
            )
        out["whole"] += complete
        out["clean"] += complete and not hyp[-1]
        u, v = strict(ref[5]), strict(hyp[5])
        out["chars"] += len(u)
        ops = editops(u, v)
        out["edits"] += sum(ops.values())
        out.update(ops)
    return out


def machine(split, method, kind):
    t = read(split + "-tess")
    p = read(split + "-paddle")
    result = {
        k: []
        for k in read("plan-v" if split == "v" else "plan")["rows"]
        if k[0] == split
    }
    if split == "r":
        result = {alias: [] for alias in read("replay")}
    for k, meta in read(split + "-boxes").items():

        def get(f):
            if f not in meta["boxes"]:
                return ""
            lang = dict(ur="arabic", hi="devanagari", mark="en").get(
                f, "latin" if method == "latin" else "en"
            )
            if method == "hybrid":
                mode = "plain" if f in ["ur", "hi"] else "thin"
            else:
                mode = kind
            if method == "tess" or (method == "hybrid" and f in ["ur", "hi", "rest"]):
                return t[f"{k}-{f}-{mode}"][0].strip()
            text = "\n".join(x.strip() for x, _ in p[f"{k}-{f}-{lang}-{mode}"])
            return text[::-1] if lang == "arabic" else text

        body = "\n".join(filter(None, [get("body"), get("rest")]))
        body = re.sub(r"(?<=-)\n", "", body)
        body = re.sub(r"\s+", " ", body).strip()
        body = re.sub(r"\s+([,;:.])", r"\1", body)
        body = re.sub(r"\s*([=—])\s*", r"\1", body)
        roman = re.match(r"[^\s,;:(\[]*", body)[0]
        result[k.split("-")[0]].append(
            [
                meta["offset"],
                get("mark"),
                get("ur"),
                get("hi"),
                roman,
                body[len(roman) :].strip(),
                "",
            ]
        )
    return result


def validate(rows, expected):
    assert set(rows) == set(expected)
    for vals in rows.values():
        assert sorted(vals, key=lambda r: r[0]) == vals
        for row in vals:
            assert len(row) == 7 and isinstance(row[0], int) and 0 <= row[0] < LIMIT
            assert all(isinstance(s, str) for s in row[1:])


def score(split):
    tag = {"d": "dev", "t": "test", "v": "validation"}[split]
    pages = [
        k
        for k in read("plan-v" if split == "v" else "plan")["rows"]
        if k.startswith(split)
    ]
    runs = {r: read(tag + r) for r in ("ABC" if split == "d" else "ABCD")}
    if split == "v":
        # First object blank on this PDF page. Preserve the misses for every
        # frozen prediction, restore only references. Label the replay separately.
        for role in "ABC":
            assert runs[role]["v4"] == []
            target = role
            if role == "C":
                target = "C-replay"
                runs[target] = runs["C"].copy()
            repair = read("recovered" + role)
            assert list(repair) == ["v4"]
            runs[target].update(repair)
    runs["hybrid"] = machine(split, "hybrid", "mixed")
    for method in ["tess", "latin", "en"]:
        for kind in ["plain", "thin"]:
            runs[method + "-" + kind] = machine(split, method, kind)
    for v in runs.values():
        validate(v, pages)
    output = {}
    for ref in "AB":
        for run, hyp in runs.items():
            if run == ref:
                continue
            data = {k: page(r, hyp[k]) for k, r in runs[ref].items()}
            totals = Counter()
            for cnt in data.values():
                totals.update(cnt)
            data["all"] = totals
            output[ref + "/" + run] = data
            print(
                ref,
                run,
                *[
                    totals[f]
                    for f in [
                        "entries",
                        "start",
                        "extra",
                        "origin",
                        "ur",
                        "ur_key",
                        "hi",
                        "hi_key",
                        "roman",
                        "tail",
                        "whole",
                        "edits",
                        "chars",
                        "notes",
                        "unknown",
                    ]
                ],
            )
    save(OUT / (tag + "-predictions.json"), runs)
    save(OUT / (tag + "-scores.json"), output)


if __name__ == "__main__":
    score(sys.argv[1])
