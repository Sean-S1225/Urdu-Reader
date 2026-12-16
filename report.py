import json, statistics, html, collections
from pathlib import Path
from audit import rows
from build import normalize


def read(name):
    return json.loads(Path("reports/" + name + ".json").read_text())


def plain(v):
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return " ".join(map(plain, v))
    if v.get("tag") == "details":
        return ""
    return plain(v.get("content", ""))


def gloss(d):
    tags, entries = d
    if isinstance(entries[0], str):
        return plain(entries[1:-1])
    return plain(
        [
            node
            for entry in entries
            for node in entry.get("content", [])
            if isinstance(node, dict) and node.get("tag") == "ol"
        ]
    )


cases = read("cases")
modes = [
    "WTY-xxx",
    "Reader-xxx",
    "WTY-ur",
    "Reader-ur",
    "Reader2-xxx",
    "Reader2-norm",
    "Reader2-ur",
    "Reader3-xxx",
    "Reader3-norm",
    "Reader3-ur",
    "Reader4-xxx",
    "Reader4-norm",
    "Reader4-ur",
]
data = {m: read(m) for m in modes}
import re


def accepts(c, d):
    tags = d[0]
    pos = c["pos"]
    if not set(tags) & {pos, {"noun": "n", "verb": "v"}.get(pos, pos)}:
        return False
    keywords = {
        "after": "after|subsequent",
        "steps": "step|measure",
        "elements": "element",
        "incidents": "incident",
        "relations": "relation",
        "arrangements": "arrangements?",
        "so_that": "so that",
        "parents": "parents",
        "election": "election",
        "elder": "elder|older",
    }
    return bool(
        re.search(
            r"\b(?:" + keywords.get(c["meaning"], re.escape(c["meaning"])) + r")\b",
            gloss(d),
            re.I,
        )
    )


if __name__ == "__main__":
    for mode in modes:
        for i, (c, r) in enumerate(zip(cases, data[mode])):
            for e in r["hits"]:
                if c["lemma"] == e["word"] and not any(
                    accepts(c, d) for d in e["defs"]
                ):
                    print(mode, i, c["meaning"], [gloss(d)[:70] for d in e["defs"]])


def classify(c, r, keys):
    hits = r["hits"]
    if c["lemma"] == "-":
        return "false positive" if hits else "correct rejection"
    if r["useful"]:
        return "lower rank" if r["rank"] > 1 else "first"
    if r["lemma"]:
        return "sense missing"
    if c["features"] == "variant":
        return "spelling"
    if c["features"] == "compound":
        return "compound missing"
    if "_" in c["surface"]:
        return "token boundary"
    if c["lemma"] not in keys:
        return "lemma missing"
    if "irregular" in c["features"] or c["surface"] in [
        "انتخابات",
        "عناصر",
        "انتظامات",
    ]:
        return "irregular link missing"
    return "regular link missing"


def score():
    for mode in modes:
        path = "raw/wty.zip" if mode.startswith("WTY") else "artifacts/Urdu-Reader.zip"
        if mode.startswith("Reader2"):
            path = "artifacts/Urdu-Reader-2.zip"
        if mode.startswith("Reader3"):
            path = "artifacts/Urdu-Reader-3.zip"
        if mode.startswith("Reader4"):
            path = "artifacts/Urdu-Reader-4.zip"
        index = {}
        keys = set()
        for row in rows(path):
            index[row[0]] = True
            if row[2] != "non-lemma":
                keys.add(row[0])
        for c, r in zip(cases, data[mode]):
            r["exact"] = c["surface"] in index
            r["normalized"] = r["exact"] or normalize(c["surface"]) in index
            r["lemma"] = any(e["word"] == c["lemma"] for e in r["hits"])
            r["rank"] = next(
                (
                    n
                    for n, e in enumerate(r["hits"], 1)
                    if e["word"] == c["lemma"] and any(accepts(c, d) for d in e["defs"])
                ),
                0,
            )
            r["useful"] = bool(r["rank"])
            r["category"] = classify(c, r, keys)


def render():
    score()
    esc = html.escape
    out = [
        """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Urdu lookup study</title><style>
body{font:16px/1.55 system-ui;color:#18313b;background:#f4f7f6;max-width:1160px;margin:auto;padding:4vw}
table{border-collapse:collapse;width:100%;background:white}th,td{padding:9px;border-bottom:1px solid #dae5e4;text-align:left}th{background:#153c48;color:white}
article{background:white;margin:24px 0;padding:22px;border-radius:12px} [lang=ur]{font:24px/2.1 "Noto Nastaliq Urdu","Geeza Pro",serif}
mark{background:#ffe5a4}summary,button{cursor:pointer}button{background:#135c5d;color:white;border:0;padding:10px;border-radius:6px}
small{color:#506774}.good{color:#006d55}.bad{color:#a2371d}section{overflow:auto}details{border-top:1px solid #ddd;padding:7px}bdi{unicode-bidi:isolate}
</style><h1>Urdu lookup study</h1>
<p>109 positive targets · 6 negative controls · 5 dictionaries · 2 profiles plus normalization controls. Each dictionary was enabled alone. The xxx profile is Any / Unknown. The ur profile adds normalization and single-step morphology. The -norm control disables native transforms, keeping normalization and all dictionary links. Reader2 adds source-listed plurals. Reader3 includes reviewed vocabulary and new scores. Reader4 adds selected CLDR labels, editorial entries and explicit forms. Several additions address these specific cases. The original held-out news targets are now regression cases because they informed development. Select an entry to inspect the returned glosses.</p>
<p>Key and normalized key are raw bank membership before and after optional normalization. Hit requires a full span. Useful requires the expected lemma, POS and an English sense cue in the same headword group. First and top three count useful groups at those ranks. Times are median / p95 milliseconds from one run with simulated IndexedDB. Keys queried include shorter prefixes and form targets.</p>"""
    ]
    for split in ["all", "development", "held-out"]:
        out.append(
            f"<h2>{'News regression' if split=='held-out' else split.title()}</h2><section><table><tr>"
            + "".join(
                "<th>" + x + "</th>"
                for x in [
                    "Setup",
                    "N",
                    "Key",
                    "Norm key",
                    "Hit",
                    "Lemma",
                    "Useful",
                    "First",
                    "Top 3",
                    "ms",
                    "Mean / max keys",
                ]
            )
            + "</tr>"
        )
        for mode in modes:
            a = [
                r
                for c, r in zip(cases, data[mode])
                if c["lemma"] != "-" and (split == "all" or c["split"] == split)
            ]
            times = sorted(r["ms"] for r in a)
            counts = [r["count"] for r in a]
            values = [
                mode,
                len(a),
                *[
                    sum(bool(r[k]) for r in a)
                    for k in ["exact", "normalized", "hits", "lemma", "useful"]
                ],
                sum(r["rank"] == 1 for r in a),
                sum(0 < r["rank"] <= 3 for r in a),
                f"{statistics.median(times):.2f} / {times[int(.95*len(a))]:.2f}",
                f"{statistics.mean(counts):.2f} / {max(counts)}",
            ]
            print(split, values)
            out.append("<tr>" + "".join(f"<td>{x}</td>" for x in values) + "</tr>")
        out.append("</table></section>")
    for mode in modes:
        categories = collections.Counter(r["category"] for r in data[mode])
        print(mode, categories)
        out.append(
            "<p><b>"
            + mode
            + "</b> · "
            + " · ".join(f"{k} {v}" for k, v in categories.items())
            + "</p>"
        )
    out.append(
        """<p>Development includes deliberately difficult inflections. The original held-out targets come from 12 adjacent news sentences, selected by hand. Neither sample estimates population coverage. Context and glosses checked by assistant, native review pending. The negative test uses six artificial strings. A lower rank indicates a wrong first choice even if another entry succeeds.</p>
<p>Local study only. UD Urdu-UDTB, IIIT-H, Bhat et al., <a href="https://github.com/UniversalDependencies/UD_Urdu-UDTB">test split</a>, CC BY-NC-SA 4.0, targets and English cues added. Glosses adapted from <a href="https://en.wiktionary.org/">Wiktionary contributors</a> via Kaikki and WTY, CC BY-SA 4.0. See SOURCES.toml.</p>
<button onclick="document.querySelectorAll('article').forEach(a=>a.hidden=false)">All cases</button>
<button onclick="document.querySelectorAll('article').forEach(a=>a.hidden=a.dataset.miss!='1')">Reader4 Urdu misses and ranking errors</button>
<button onclick="document.querySelectorAll('article').forEach(a=>a.hidden=a.dataset.news!='1')">News only</button>"""
    )
    for i, c in enumerate(cases):
        s = c["sentence"]
        a = c["start"]
        b = c["end"]
        miss = int(
            data["Reader4-ur"][i]["category"] not in ("first", "correct rejection")
        )
        out.append(
            f"""<article data-miss="{miss}" data-news="{int(c['split']=='held-out')}"><small>{i+1} · {esc(c['source'])} · [{a}, {b})</small>
        <div lang="ur" dir="rtl">{esc(s[:a])}<mark>{esc(s[a:b])}</mark>{esc(s[b:])}</div>
        <p><bdi lang="ur">{esc(c['lemma'])}</bdi> · {esc(c['meaning'])} · {c['pos']} · {esc(c['features'])}</p>"""
        )
        for mode in modes:
            r = data[mode][i]
            color = "good" if r["category"] in ("first", "correct rejection") else "bad"
            words = " · ".join(
                '<bdi lang="ur">' + esc(e["word"]) + "</bdi>" for e in r["hits"]
            )
            out.append(
                f'<details><summary class="{color}">{mode} · {r["category"]} · {words or "—"}</summary>{r["ms"]:.3f} ms · {r["count"]} keys · longest match {r["originalTextLength"]}'
            )
            for e in r["hits"]:
                out.append(
                    '<p><bdi lang="ur">'
                    + esc(e["word"])
                    + "</bdi> "
                    + esc(
                        " / ".join(" → ".join(t) for t in e["pre"] + e["chains"] if t)
                        or "direct"
                    )
                    + "</p>"
                )
                for d in e["defs"]:
                    out.append(
                        "<p><b>"
                        + esc(" ".join(d[0]))
                        + "</b> "
                        + esc(gloss(d))
                        + "</p>"
                    )
            out.append("</details>")
        out.append("</article>")
    Path("reports/index.html").write_text("\n".join(out))
    Path("reports/scores.json").write_text(json.dumps(data, ensure_ascii=False))


if __name__ == "__main__":
    render()
