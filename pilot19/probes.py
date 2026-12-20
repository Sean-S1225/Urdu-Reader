"""Exploratory evidence checks. Read-only, no suggestions applied to drafts."""
from collections import Counter
from score import read, exact
from verify import check


def probe(fresh):
    data = read("new-cross" if fresh else "cross")
    r, n = ("R", "N") if fresh else ("R1", "N1")
    candidates = ["Tplain", "Tthin", "Pplain", "Pthin"]
    print(len(data), "heads")
    for condition in ("all", "R", "RN", "local"):
        counts = Counter()
        for row in data:
            d = row["values"]

            def eligible(v):
                if not d[v][0] or "�" in d[v][0]:
                    return False
                if condition == "all":
                    return True
                if condition == "local":
                    return check(d[v][0], d[v][2], d[v][1])["status"] == "compatible"
                return (
                    check(d[v][0], d[r][2], d[n][1] if condition == "RN" else "")[
                        "status"
                    ]
                    == "compatible"
                )

            values = list(dict.fromkeys(d[v][0] for v in candidates if eligible(v)))
            counts["any"] += bool(values)
            counts["unique"] += len(values) == 1
            for role in "AB":
                counts[role + "-available"] += any(exact(t, d[role][0]) for t in values)
                counts[role + "-unique-match"] += len(values) == 1 and exact(
                    values[0], d[role][0]
                )
        print(condition, counts)
    for role in "AB":
        bypage = Counter()
        for row in data:
            d = row["values"]
            for i in [""] if fresh else "12":
                bypage[row["page"]] += int(exact(d[role][0], d["UR" + i][0])) - int(
                    exact(d[role][0], d["U" + i][0])
                )
        print(role, "UR minus U per populated band", bypage)


def verify_pairs():
    data = {row["id"]: row["values"] for row in read("cross") + read("new-cross")}
    spot = read("spot-manual")
    stats = Counter()
    for r in spot["results"]["A-False-1.25"]:
        if r["score"] < 0.85:
            continue
        query, neighbor = [data[spot["ids"][r[t]]] for t in "ij"]
        roman = query["R1" if "R1" in query else "R"][2]
        candidate = neighbor["A"][0]
        stats[r["hit"], check(candidate, roman)["status"]] += 1
        if r["hit"] and not exact(neighbor["A"][2], query["A"][2]):
            stats["roman_diff"] += 1
    print("Assuming known neighbor label", stats)


if __name__ == "__main__":
    probe(False)
    probe(True)
    verify_pairs()
