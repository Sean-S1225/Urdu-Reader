"""Use blinded readings for paired context and verification probes."""
from collections import Counter
from score import read, key, exact
from sample import OUT, save
from verify import check


def rows(fresh):
    split = "z" if fresh else "u"
    boxes = read(split + "-boxes")
    refs = {r: read("xref" + r) for r in "AB"} if fresh else read("replay-predictions")
    modes = (
        ["U", "UR", "R", "N"]
        if fresh
        else [k + d for k in ("U", "UR", "UN", "UNR") for d in "12"] + ["R1", "N1"]
    )
    blind = {k: read("trial" + k if fresh else k) for k in modes}
    for data in blind.values():
        assert set(data) == {str(i + 1) for i in range(len(boxes))}
    t = read(split + "-tess")
    p = read(split + "-paddle")
    if fresh:
        for role in refs.values():
            assert set(role) == {f"x{i}" for i in range(1, 9)}
            assert sum(map(len, role.values())) == len(boxes)
    for n, m in boxes.items():
        k, i = m["region"], m["index"]
        num = str(int(n.lstrip("z")))
        item = {}
        for r in "AB" if fresh else ["A", "B", "C", "tess-plain", "hybrid-mixed"]:
            a = refs[r][k][i]
            if fresh:
                assert abs(a[0] - m["offset"]) <= 32
            item[r] = a[1:4] if fresh else a[2:5]
        notes = {}
        for role, d in blind.items():
            value, note = d[num]
            field = dict(R=2, N=1, U=0)[role[0]]
            item[role] = ["", "", ""]
            item[role][field] = value
            notes[role] = note
        for variant in ["plain", "thin"]:
            for engine in ("T", "P"):
                fields = []
                for f, lang in zip(
                    ["ur", "hi", "body"], ["arabic", "devanagari", "latin"]
                ):
                    result = ""
                    if f in m["boxes"]:
                        if engine == "T":
                            result = t[f"{n}-{f}-{variant}"][0].strip()
                        else:
                            result = p[f"{n}-{f}-{lang}-{variant}"][0][0]
                            if f == "ur":
                                result = result[::-1]
                    fields.append(result)
                item[engine + variant] = fields
        yield dict(id=n, page=k, index=i, values=item, notes=notes)


def matched(x, y, f):
    return bool(key(x, f)) and key(x, f) == key(y, f) and "�" not in x + y


def score(fresh):
    data = list(rows(fresh))
    save(OUT / ("new-cross.json" if fresh else "cross.json"), data)
    obs = [r["values"] for r in data]
    both = [d for d in obs if exact(d["A"][0], d["B"][0])]
    print("n", len(obs), "A=B Urdu", len(both))
    for v in obs[0]:
        print(v, end=" ")
        for i, f in enumerate(["ur", "hi", "roman"]):
            if not any(d[v][i] for d in obs):
                continue
            print(f, end=" ")
            for ref in "AB":
                pairs = [(d[ref][i], d[v][i]) for d in obs if d[ref][i]]
                print(
                    (
                        sum(exact(x, y) for x, y in pairs),
                        sum(matched(x, y, f) for x, y in pairs),
                        len(pairs),
                    ),
                    end=" ",
                )
        if any(d[v][0] for d in obs):
            print("cons", sum(exact(d[v][0], d["A"][0]) for d in both), end=" ")
        if v in data[0]["notes"]:
            print("notes", sum(bool(r["notes"][v]) for r in data), end=" ")
        print()
    for ref in "AB":
        for group in ["all", "present", "absent"]:
            pool = [
                d
                for d in obs
                if group == "all" or bool(d[ref][1]) == (group == "present")
            ]
            for mode in ["UR"] if fresh else ["UR", "UN", "UNR"]:
                pairs = Counter(
                    (exact(d[ref][0], d["U" + s][0]), exact(d[ref][0], d[mode + s][0]))
                    for s in ([""] if fresh else "12")
                    for d in pool
                )
                same = pairs[True, True]
                print(
                    ref,
                    group,
                    mode,
                    len(pool),
                    "old/new/gain/loss",
                    same + pairs[True, False],
                    same + pairs[False, True],
                    pairs[False, True],
                    pairs[True, False],
                )
    r, n = ("R", "N") if fresh else ("R1", "N1")
    for v in (
        ["U", "UR"] if fresh else ["U1", "U2", "C", "tess-plain", "hybrid-mixed"]
    ) + ["Tplain", "Tthin", "Pplain", "Pthin"]:
        for signal in ("R", "RN", "self"):
            if signal == "self" and not any(d[v][2] for d in obs):
                continue
            out = []
            for subset, ref in [(obs, "A"), (obs, "B"), (both, "A")]:
                c = Counter()
                for d in subset:
                    u, h, l = d[v]
                    states = (
                        check(u, l, h)
                        if signal == "self"
                        else check(u, d[r][2], d[n][1] if signal == "RN" else "")
                    )
                    c[exact(u, d[ref][0]), states["status"]] += 1
                out.append(
                    "/".join(
                        str(c[b, s])
                        for b in (False, True)
                        for s in ("conflict", "unknown", "compatible")
                    )
                )
            print(v, signal, *out)


if __name__ == "__main__":
    score(False)
    score(True)
