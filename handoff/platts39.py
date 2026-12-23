"""Local side-by-side Platts review. Only read canonical JSON and pinned images."""
import json, re, hashlib, statistics
from datetime import datetime
from pathlib import Path
from collections import Counter
from check36 import LIVE, check, text, require, file
from review38 import align
from score37 import exact

OUT = Path("reports/m39")


def main():
    OUT.mkdir(exist_ok=True)
    plan = json.loads(text(Path("reports/m36/plan.json")))["jobs"]
    pages = json.loads(text(Path("reports/m36/pages.json")))
    q = json.loads(text(LIVE / "tasks.json"))
    times = []

    def read(name):
        j = q[name]
        require(
            j["state"] in ("review", "accepted")
            and re.fullmatch(name + "-[a-f0-9]{12}", j["run"]),
            "run",
        )
        d = LIVE / "reports" / j["run"]
        check(d, plan[name], inventory=[])
        if name.startswith("p36-full"):
            t = [
                datetime.fromisoformat(h[0])
                for h in j["history"]
                if h[1] == j["run"] and h[2] in ("claim", "submit")
            ]
            times.append((t[1] - t[0]).total_seconds())
        return next(iter(json.loads(text(d / "result.json")).values()))

    cards = []
    for region, p in pages.items():
        for name, _, y, _, end, digest in p["tiles"]:
            require(
                re.fullmatch("p[12]-[0-9]+[LR]-[0-9]+.png", name)
                and hashlib.sha256(file(Path("reports/m36/scans") / name)).hexdigest()
                == digest,
                "image",
            )
        primary = read("p36-full-" + region.lower())
        key = "p36-heads-" + region.lower()
        repeat = read(key) if key in plan else []
        matches = dict(align(primary, repeat))
        require(len(matches) == len(repeat), "unmatched second start")
        leading = text(
            LIVE / "reports" / q["p36-full-" + region.lower()]["run"] / "leading.txt"
        ).strip()
        if leading != "[none]":
            end = primary[0][0] + 50 if primary else p["tiles"][-1][4]
            images = [
                (t[0], 0, min(t[4], end) - t[2]) for t in p["tiles"] if t[2] < end
            ]
            cards.append(
                dict(
                    region=region,
                    flags=["continuation"],
                    row=[
                        0,
                        "",
                        "",
                        "",
                        "",
                        leading,
                        "Check previous column against this fragment.",
                    ],
                    second=None,
                    images=images,
                )
            )
        for i, r in enumerate(primary):
            y = r[0]
            end = primary[i + 1][0] if i + 1 < len(primary) else p["tiles"][-1][4]
            other = repeat[matches[i]] if i in matches else None
            flags = []
            if other:
                flags = [
                    label
                    for n, label in enumerate(("origin", "Urdu", "Hindi", "Roman"), 1)
                    if exact(r[n]) != exact(other[n])
                ]
            elif repeat:
                flags.append("unpaired")
            if "�" in "".join(r[1:6]):
                flags.append("illegible")
            if not r[5]:
                flags.append("empty tail")
            if i + 1 == len(primary):
                flags.append("column end")
            images = [
                (t[0], max(0, y - 90 - t[2]), min(t[4], end + 50) - t[2])
                for t in p["tiles"]
                if t[4] > y - 90 and t[2] < end + 50
            ]
            cards.append(
                dict(region=region, flags=flags, row=r, second=other, images=images)
            )
    print(
        len(cards),
        Counter(f for c in cards for f in c["flags"]),
        sum(times) / 3600,
        statistics.median(times),
    )
    issues = json.loads(text(Path("reports/m38/review.json")))["issues"]
    for v in "AB":
        differences = [(i[5], i[6]) for i in issues if i[0] == v and i[2] == "tail"]

        def tokens(s):
            return re.findall("[a-zA-Z]+|[0-9]+", s)

        print(
            v,
            len(differences),
            "space only",
            sum(
                a.split() == b.split() or "".join(a.split()) == "".join(b.split())
                for a, b in differences
            ),
            "ASCII word or number differences",
            sum(tokens(a) != tokens(b) for a, b in differences),
        )
    body = (
        Path("handoff/platts39.html")
        .read_text()
        .replace(
            "/*DATA*/ []", json.dumps(cards, ensure_ascii=False).replace("<", "\\u003c")
        )
    )
    require("/*DATA*/" not in body and len(cards) >= 1117, "missing review rows")
    (OUT / "Platts-review.html").write_text(body)


if __name__ == "__main__":
    main()
