"""Offline inspection of drafts and spelling alternatives. No draft enters the web payload."""
import json
from pathlib import Path
from cross24 import OUT, OTHER, grouped, collect, Draft, reading
from check14 import payload
from details17 import fonts


def records(name):
    with (OUT / (name + ".jsonl")).open() as f:
        return [json.loads(line) for line in f]


def build():
    heads, examples = collect(payload("Lafz-web-preview.html"))
    groups = grouped(examples)
    held = {
        t
        for t in groups["hi"].keys() & groups["ur"].keys()
        if all(len(groups[l][t]) == 1 for l in OTHER)
    }
    train = {
        l: {k: v for k, v in items.items() if v["en"].strip() not in held}
        for l, items in examples.items()
    }
    engine = Draft(heads, train)
    bank = {}
    for (lang, w), alternatives in engine.links.items():
        target = OTHER[lang]
        chosen, reason = engine.choose(lang, w, "")
        bank[w] = [
            chosen,
            reason,
            [
                [
                    c,
                    sorted(set(e["r"] for e in heads[target].get(c, []) if e["r"])),
                    list(
                        dict.fromkeys(
                            s["g"] for e in heads[target].get(c, []) for s in e["s"]
                        )
                    )[:3],
                ]
                for c in sorted(alternatives)
            ],
        ]
    rows = []
    for l in OTHER:
        tests = {r["text"]: r for r in records("check-" + l)}
        for row in records("candidates-" + l):
            rows.append(tests.get(row["text"], row))
    rows.sort(
        key=lambda r: (
            not bool(r["draft"]),
            not r.get("equal", False),
            abs(len(r["trace"]) - 6),
        )
    )
    css, license_info = fonts()
    data = json.dumps(
        dict(rows=rows, bank=bank, licenses=license_info),
        ensure_ascii=False,
        separators=(",", ":"),
    )
    html = (
        Path("site/lab24.html")
        .read_text()
        .replace("/*FONTS*/", css)
        .replace("/*PAYLOAD*/null", data.replace("<", "\\u003c"))
    )
    Path("artifacts/Lafz-Script-Lab.html").write_text(html)


if __name__ == "__main__":
    build()
