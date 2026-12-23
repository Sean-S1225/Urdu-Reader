"""Measure one-new-surface opportunities. Do not infer lemma mastery or publish."""
from check14 import payload
from frequency import norm, TOKEN, news
from coverage13 import wikirows
from pathlib import Path
import re, json, csv, html

OUT = Path("reports/m39")


def measure(db, l):
    freq = news(l)[0]
    wiki = {w: r for w, c, d, r in wikirows(l) if r <= 30000}
    pool = {}
    for e in db["entries"]:
        if e["l"] != l or e["k"] not in ("Reader", "Hindi"):
            continue
        for s in e["s"]:
            for src, en, roman, spans, labels in s["x"]:
                if not en:
                    continue
                tokens = [norm(l, w) for w in TOKEN[l].findall(src)]
                if (
                    labels
                    or not 3 <= len(tokens) <= 12
                    or not re.search("[.!?؟۔।]$", src.strip())
                    or re.search("[a-zA-Z0-9]", src)
                ):
                    continue
                if re.search(
                    r"\b(sex|murder|rape|kill|suicide|fuck|die|death|idiot|war)\w*\b",
                    en,
                    re.I,
                ):
                    continue
                target = norm(l, e["w"])
                aligned = target in tokens and any(
                    norm(l, src[i:j]) == target for i, j in spans
                )
                pair = (src, en)
                if pair not in pool or aligned:
                    pool[pair] = dict(
                        tokens=tokens,
                        target=target if aligned else None,
                        meaning=s["g"],
                        source=s["u"],
                        word=e["w"],
                        reading=e["r"],
                        roman=roman,
                    )
    out = {}
    for name, ranks in [
        ("wiki", wiki),
        ("news", {w: r for r, (w, c) in enumerate(freq.most_common(), 1)}),
    ]:
        report = {}
        for k in [100, 500, 1000, 2000, 5000]:
            known = {w for w, r in ranks.items() if r <= k}
            found = set()
            aligned = set()
            count = 0
            for d in pool.values():
                new = set(d["tokens"]) - known
                if len(new) != 1:
                    continue
                count += 1
                found.update(new)
                if d["target"] in new:
                    aligned.update(new)
            report[k] = [len(known), count, len(found), len(aligned)]
        out[name] = report
    print(l, len(pool), out)
    (OUT / (l + "-core.json")).write_text(json.dumps(out))
    if l == "ur":
        known = {w for w, r in wiki.items() if r <= 500}
        start = sorted(known)
        cards = []
        while True:
            choices = []
            for (src, en), d in pool.items():
                w = d["target"]
                if not w or set(d["tokens"]) - known != {w}:
                    continue
                choices.append(
                    (wiki.get(w, 50000) + abs(len(d["tokens"]) - 6) * 120, src, en, d)
                )
            if not choices:
                break
            _, src, en, d = min(choices)
            cards.append(dict(d, src=src, en=en))
            known.add(d["target"])
        (OUT / "candidates.json").write_text(
            json.dumps(dict(start=start, cards=cards), ensure_ascii=False)
        )
        print(len(cards))
        for i, c in enumerate(cards[:30]):
            print(i, c["word"], c["src"], c["en"][:65])


def export(indices):
    data = json.loads((OUT / "candidates.json").read_text())
    known = set(data["start"])
    with open("artifacts/Lafz-Urdu-Pilot.tsv", "w") as f:
        f.write("#separator:Tab\n#html:true\n#columns:Front\tBack\n")
        writer = csv.writer(f, delimiter="\t")
        for i in indices:
            c = data["cards"][i]
            assert set(c["tokens"]) - known == {c["target"]}
            known.add(c["target"])

            def clean(s):
                return html.escape(" ".join(s.split()))

            front = (
                '<div lang="ur" dir="rtl" style="font-size:1.5em;line-height:2.2">'
                + clean(c["src"])
                + "</div>"
            )
            back = (
                '<b lang="ur" dir="rtl">'
                + clean(c["word"])
                + "</b> · "
                + clean(c["reading"])
                + "<br>"
                + clean(c["meaning"])
                + "<hr>"
                + clean(c["en"])
                + '<br><small><a href="'
                + clean(c["source"])
                + '">English Wiktionary contributors</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · selected and reformatted with AI assistance</small>'
            )
            writer.writerow([front, back])


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    db = payload("Lafz-web-preview.html")
    for l in ["ur", "hi"]:
        measure(db, l)
    export([0, 1, 3, 4, 5, 7, 11, 12, 13, 16])
