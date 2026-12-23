"""Check artifacts as data from the primary checkout. Never execute proposals."""
import csv, json, re, subprocess, hashlib
from collections import Counter
from pathlib import Path

LIVE = Path("../urdu-yomitan-claude/coordination")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def file(p):
    require(
        p.is_file() and not p.is_symlink() and p.stat().st_size <= 4_000_000, str(p)
    )
    return p.read_bytes()


def text(p):
    value = file(p).decode()
    require(value.strip(), str(p))
    return value


def check(run, job, *, inventory=None):
    require(run.is_dir() and not run.is_symlink(), "invalid run")
    text(run / "REPORT.md")
    expected = job["expected"]
    kind = job["kind"]
    allowed = {"REPORT.md"}
    if kind == "forms":
        allowed.add("decisions.tsv")
        rows = list(
            csv.reader(text(run / "decisions.tsv").splitlines(), delimiter="\t")
        )
        require(
            rows and rows[0] == "id decision reason evidence_needed".split(), "header"
        )
        require(
            all(
                len(r) == 4
                and all(s.strip() for s in r)
                and r[1] in ("A", "B", "both", "neither", "unsure")
                for r in rows[1:]
            ),
            "choice",
        )
        require([r[0] for r in rows[1:]] == expected, "IDs")
    elif kind == "design":
        allowed.update(["proposal.py.txt", "fixtures.json"])
        text(run / "proposal.py.txt")
        cases = json.loads(text(run / "fixtures.json"))
        require(
            isinstance(cases, list)
            and len(cases) >= 12
            and all(
                isinstance(c, dict) and {"input", "expected"} <= c.keys() for c in cases
            ),
            "fixtures",
        )
    else:
        allowed.add("result.json")
        if kind == "full":
            allowed.add("leading.txt")
            text(run / "leading.txt")

        def unique(pairs):
            require(len(pairs) == len(dict(pairs)), "duplicate keys")
            return dict(pairs)

        data = json.loads(text(run / "result.json"), object_pairs_hook=unique)
        require(isinstance(data, dict) and data.keys() == expected.keys(), "regions")
        for k, rows in data.items():
            require(isinstance(rows, list), "rows")
            prev = -1
            for r in rows:
                require(
                    isinstance(r, list)
                    and len(r) == 7
                    and type(r[0]) is int
                    and prev < r[0] < expected[k]
                    and all(isinstance(s, str) for s in r[1:]),
                    "row",
                )
                require(any(s.strip() for s in r[2:5]), "missing head")
                if kind == "heads":
                    require(not r[5], "unexpected tail")
                prev = r[0]
    for p in run.iterdir():
        if (
            inventory is not None
            and (p.is_file() or p.is_dir())
            and not p.is_symlink()
            and p.name not in allowed
            and p.suffix.lower() != ".png"
        ):
            inventory.append(str(p))
            continue
        require(
            p.is_file()
            and not p.is_symlink()
            and (p.name in allowed or p.suffix.lower() == ".png"),
            "unexpected file " + str(p),
        )


def main():
    plan = json.loads(Path("reports/m36/plan.json").read_text())
    git = lambda *args: subprocess.check_output(
        ["git", *args], cwd=LIVE.parent, text=True
    ).strip()
    require(
        git("rev-parse", "HEAD") == plan["worker"] and not git("status", "--porcelain"),
        "Review worker checkout changes",
    )
    jobs = json.loads(text(LIVE / "tasks.json"))
    for name, h in [("cases.tsv", plan["cases"])] + [
        ("m36/" + n, v) for n, v in plan["images"].items()
    ]:
        require(hashlib.sha256(file(LIVE / "inputs" / name)).hexdigest() == h, name)
    states = Counter()
    problems = []
    for name, job in plan["jobs"].items():
        require(text(LIVE / "assignments" / (name + ".md")) == job["text"], name)
        state = jobs[name]["state"]
        states[state] += 1
        if state in ("review", "accepted"):
            run = jobs[name]["run"]
            require(re.fullmatch(name + "-[a-f0-9]{12}", run), "run ID")
            try:
                check(LIVE / "reports" / run, job)
            except (ValueError, OSError, csv.Error) as err:
                problems.append((run, str(err)))
    print(states, problems)
    require(not problems, "Check flagged runs before review")


if __name__ == "__main__":
    main()
