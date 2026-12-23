"""Audit canonical submissions separately from the strict file inventory gate."""
import json, csv
from collections import Counter
from functools import lru_cache
from pathlib import Path
from check36 import LIVE, text, check, require
from score37 import exact, folded


def align(a, b):
    @lru_cache(None)
    def best(i, j):
        if i == len(a) or j == len(b):
            return 0, 0, ()
        options = [best(i + 1, j), best(i, j + 1)]
        d = abs(a[i][0] - b[j][0])
        if d <= 32:
            n, c, pairs = best(i + 1, j + 1)
            options.append((n + 1, c - d, ((i, j),) + pairs))
        return max(options)

    return best(0, 0)[2]


def compare(label, base, repeat, issues):
    count = Counter()
    for key, rows in repeat.items():
        ref = base[key]
        matches = align(ref, rows)
        count.update(reference=len(ref), second=len(rows), paired=len(matches))
        for side, data, used in [
            ("reference", ref, {i for i, j in matches}),
            ("second", rows, {j for i, j in matches}),
        ]:
            for idx, r in enumerate(data):
                if idx not in used:
                    issues.append([label, key, side, r[0], r[1:5]])
        for i, j in matches:
            a, b = ref[i], rows[j]
            for k, field in enumerate(["origin", "ur", "hi", "roman", "tail"], 1):
                if k == 5 and label == "repeat":
                    continue
                if not (a[k] or b[k]):
                    continue
                count[field] += 1
                if exact(a[k]) == exact(b[k]):
                    count[field + "_same"] += 1
                else:
                    issues.append([label, key, field, a[0], b[0], a[k], b[k]])
                if field == "ur" and folded(a[k]) == folded(b[k]):
                    count["ur_fold_same"] += 1
    print(label, dict(count))


def morphology(q):
    def read(path):
        return list(csv.DictReader(text(path).splitlines(), delimiter="\t"))

    def key(r):
        return r["lang"], r.get("line", r.get("source_line")), r["cell"]

    original = {
        (lang, r["line"], r["cell"]): r
        for lang in ("hi", "ur")
        for r in read(Path("reports/m33") / (lang + ".tsv"))
        if r["outcome"] in ("conflict", "regression")
    }
    evidence = {key(r): r for r in read(Path("reports/m32/evidence.tsv"))}
    cases = {r["id"]: r for r in read(LIVE / "inputs/cases.tsv")}
    require(
        len(cases) == len(original) == 271
        and set(map(key, cases.values())) == set(original),
        "case coverage",
    )
    audit = {}
    for name, job in q.items():
        if not (name in ("01-forms", "04-forms") or name.startswith("m36-forms-")):
            continue
        run = job["run"]
        require(
            job["state"] in ("review", "accepted")
            and run.startswith(name + "-")
            and Path(run).name == run,
            "forms run",
        )
        for r in read(LIVE / "reports" / run / "decisions.tsv"):
            i = r["id"]
            c = cases[i]
            row = original[key(c)]
            d = r["decision"]
            require(
                i not in audit
                and d in ("A", "B", "neither", "both", "unsure")
                and {c["A"], c["B"]} == {row["new"], row["reference"]}
                and all(c[k] == row[k] for k in ("lemma", "gender", "pos")),
                "case identity",
            )
            choice = (
                ("rule" if c[d] == row["new"] else "table") if d in ("A", "B") else d
            )
            ev = evidence.get(key(c))
            support = ""
            if (
                ev
                and ev["status"] in ("repeated tagged", "reviewed context")
                and ev["choice"] in ("rule", "table")
            ):
                field = "prediction" if ev["choice"] == "rule" else "reference"
                if ev[field] == row["new"]:
                    support = "rule"
                elif ev[field] == row["reference"]:
                    support = "table"
            audit[i] = dict(case=c, decision=r, choice=choice, support=support, run=run)
    require(audit.keys() == cases.keys(), "missing judgments")
    print(
        "forms",
        Counter(r["choice"] for r in audit.values()),
        "corpus vs choice",
        Counter((r["support"], r["choice"]) for r in audit.values() if r["support"]),
    )
    return audit


def main():
    plan = json.loads(text(Path("reports/m36/plan.json")))["jobs"]
    q = json.loads(text(LIVE / "tasks.json"))
    extra = []
    issues = []
    data = {k: {} for k in ("heads", "full", "control")}
    for name, job in plan.items():
        run = q[name]["run"]
        require(
            q[name]["state"] in ("review", "accepted")
            and run.startswith(name + "-")
            and Path(run).name == run,
            "state",
        )
        root = LIVE / "reports" / run
        check(root, job, inventory=extra)
        kind = job["kind"]
        if kind in data:
            rows = json.loads(text(root / "result.json"))
            require(not data[kind].keys() & rows.keys(), "duplicate region")
            data[kind].update(rows)
    print(
        "extra",
        len(extra),
        len({Path(p).parent for p in extra}),
        Counter(Path(p).suffix for p in extra),
    )
    full = [r for rows in data["full"].values() for r in rows]
    print(
        "full",
        len(full),
        "unreadable marker",
        sum("�" in "".join(r[1:6]) for r in full),
        "empty tails",
        sum(not r[5] for r in full),
    )
    compare("repeat", data["full"], data["heads"], issues)
    for v in "AB":

        def read(prefix):
            return json.loads(text(Path("reports/p19") / (prefix + v + ".json")))

        ref = {
            **read("test"),
            **read("validation"),
            "recovered": read("recovered")["v4"],
        }
        compare(v, ref, data["control"], issues)
    for title in ["asifiya", "noor"]:
        root = LIVE / "reports" / q["u37-" + title + "-edition"]["run"]
        rows = list(
            csv.DictReader(text(root / "pages.tsv").splitlines(), delimiter="\t")
        )
        print(
            title,
            len(rows),
            len(set(r["url"] for r in rows)),
            Counter(r["volume"] for r in rows),
        )
    out = Path("reports/m38")
    out.mkdir(exist_ok=True)
    (out / "review.json").write_text(
        json.dumps(
            dict(extra=extra, issues=issues, forms=morphology(q)),
            ensure_ascii=False,
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
