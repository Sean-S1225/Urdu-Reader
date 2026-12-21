"""Measure shared spelling links and draft candidate script renderings offline."""
from collections import Counter, defaultdict
from html import escape
import json
from pathlib import Path
import re
import unicodedata as ud

from check14 import payload
from english import normalize

OUT = Path("reports/m24")
OTHER = {"hi": "ur", "ur": "hi"}
# Parse runs with combining marks attached. Reject mixed script input, not
# punctuation or numbers. English and transliteration are separate evidence.
SCRIPT = {"hi": re.compile("[ऀ-ॣॱ-ॿ]+"), "ur": re.compile("[ء-غـ-ْٰ٘ٹ-ۓ]+")}
ROM = re.compile("[a-zA-ZÀ-ʯ̀-ͯḀ-ỿ]+")
PUNCT = {"hi": str.maketrans("।?,", "۔؟،"), "ur": str.maketrans("۔؟،", "।?,")}
# A missing alternative in the extract isn't confirmation of uniqueness.
RISK = {"hi": {"आम", "कल"}, "ur": {"پل", "میں", "کل", "کیا", "ہے", "اور", "یہ", "وہ"}}


def norm(l, word):
    return ud.normalize("NFC", normalize(l, word))


def reading(text):
    return ud.normalize("NFC", text).lower().replace("’", "'").strip("'")


def glosses(e):
    return {
        part.strip().lower()
        for s in e["s"]
        for part in re.split("[,;]", s["g"])
        if len(part.strip()) > 1
    }


def tokens(l, text):
    return [norm(l, m.group()) for m in SCRIPT[l].finditer(text)]


def collect(d):
    heads = {l: defaultdict(list) for l in OTHER}
    examples = {l: {} for l in OTHER}
    for e in d["entries"]:
        if e["k"] not in ("Reader", "Hindi"):
            continue
        l = e["l"]
        heads[l][norm(l, e["w"])].append(e)
        for s in e["s"]:
            for text, en, roman, *_ in s["x"]:
                examples[l].setdefault(
                    " ".join(text.split()),
                    dict(text=text, en=en, roman=roman, source=s["u"], sense=s["i"]),
                )
    return heads, examples


def gender(e):
    return {q for s in e["s"] for q in s["q"] if q in {"masculine", "feminine"}}


def align(heads, notes):
    links = []
    for h, entries in heads["hi"].items():
        for hi in entries:
            for u in sorted({norm("ur", c) for c in hi["c"]}):
                for ur in heads["ur"].get(u, []):
                    if hi["p"] != ur["p"]:
                        continue
                    row = dict(
                        hi=h,
                        ur=u,
                        pos=hi["p"],
                        shared=sorted(glosses(hi) & glosses(ur)),
                        reading=bool(hi["r"]) and reading(hi["r"]) == reading(ur["r"]),
                        gender_conflict=bool(
                            gender(hi)
                            and gender(ur)
                            and gender(hi).isdisjoint(gender(ur))
                        ),
                    )
                    for l, e in (("hi", hi), ("ur", ur)):
                        info = notes.get(str(e.get("notes")), {})
                        row[l + "_fields"] = [
                            k
                            for k, present in {
                                "gender": gender(e),
                                "origin": info.get("origin"),
                                "ipa": info.get("ipa"),
                                "table": e.get("grid"),
                                "example": any(s["x"] for s in e["s"]),
                                "expression": " " in e["w"],
                            }.items()
                            if present
                        ]
                        row[l + "_ids"] = [s["i"] for s in e["s"]]
                    links.append(row)
    return links


def roman_tokens(l, item):
    r = ROM.findall(reading(item["roman"]))
    words = tokens(l, item["text"])
    if len(r) != len(words):
        return [(w, "") for w in words]
    return list(zip(words, r))


class Draft:
    def __init__(self, heads, examples):
        self.links = defaultdict(set)
        self.readings = defaultdict(set)
        self.corpus = defaultdict(Counter)
        for l, group in heads.items():
            for w, entries in group.items():
                for e in entries:
                    for c in e["c"]:
                        self.links[l, w].add(norm(OTHER[l], c))
                    if e["r"]:
                        self.readings[l, reading(e["r"])].add(w)
            for item in examples[l].values():
                for w, r in roman_tokens(l, item):
                    if r:
                        self.corpus[l, r][w] += 1

    def choose(self, l, w, r):
        target = OTHER[l]
        linked = self.links.get((l, w), set())
        via_head = self.readings.get((target, r), set())
        via_examples = self.corpus.get((target, r), {})
        via = set(via_examples) | via_head
        if linked:
            candidates = linked & via
            if len(candidates) == 1:
                chosen = next(iter(candidates))
                if w not in RISK[l] or len(via) == 1:
                    return chosen, "link+reading"
            if len(linked) == 1 and not via and w not in RISK[l]:
                return next(iter(linked)), "link"
            return None, "ambiguous" if len(linked) > 1 else "conflict"
        if len(via) == 1 and w not in RISK[l]:
            chosen = next(iter(via))
            if via_examples.get(chosen, 0) >= 2:
                return chosen, "repeated-reading"
        return None, "ambiguous" if len(via) > 1 else "unknown"

    def convert(self, l, item):
        pairs = roman_tokens(l, item)
        results = [self.choose(l, w, r) for w, r in pairs]
        it = iter(results)
        tail = SCRIPT[l].sub("", item["text"])
        invalid = any(ud.category(c).startswith(("L", "M")) for c in tail)
        draft = None
        if results and not invalid and all(w for w, _ in results):
            draft = (
                SCRIPT[l].sub(lambda _: next(it)[0], item["text"]).translate(PUNCT[l])
            )
        return dict(
            **item,
            lang=l,
            draft=draft,
            mixed=invalid,
            trace=[[w, r, t, method] for (w, r), (t, method) in zip(pairs, results)],
        )


def grouped(examples):
    result = {l: defaultdict(list) for l in OTHER}
    for l, items in examples.items():
        for row in items.values():
            if row["en"].strip():
                result[l][row["en"].strip()].append(row)
    return result


def lines(name, items):
    with (OUT / (name + ".jsonl")).open("w") as f:
        for row in items:
            print(json.dumps(row, ensure_ascii=False), file=f)


def review(rows):
    parts = [
        """<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Lafz · Script comparison</title>
    <style>body{font:16px/1.5 system-ui;max-width:820px;padding:1rem;margin:auto;background:#faf8f2;color:#173d35}
    article{background:white;margin:1em 0;border:1px solid #dbdfd7;border-radius:12px;padding:1.3em}
    p{font-size:1.45rem;line-height:1.8;margin:.2rem 0}p:lang(ur){font-family:'Noto Nastaliq Urdu',serif;line-height:2.5}
    a,summary{color:#a83617}summary{cursor:pointer}small{color:#62736c}details{margin-top:.6em}</style>
    <h1>Lafz · Script comparison</h1><div>Research drafts only. Both source examples share an English translation.
    Their wording may differ. This unfiltered sample may contain offensive language.</div>"""
    ]
    for row in sorted(rows, key=lambda r: r["equal"]):
        l = row["lang"]
        t = OTHER[l]

        def line(lang, text):
            return f'<p dir="auto" lang="{lang}">{escape(text)}</p>'

        parts.append(
            "<article><small>"
            + l.upper()
            + " → "
            + t.upper()
            + " · "
            + escape(row["en"])
            + "</small>"
            + line(l, row["text"])
            + "<small>Experimental rendering</small>"
            + line(t, row["draft"])
            + "<details><summary>Compare with the other Wiktionary example</summary>"
            + line(t, row["ref"])
            + (
                "Same normalized tokens"
                if row["equal"]
                else "Different normalized tokens"
            )
            + "<br>"
            + " · ".join(escape(x[3]) for x in row["trace"])
            + "</details>"
        )
        for label, key in [("Original", "source"), ("Comparison", "ref_source")]:
            addr = row[key]
            if addr.startswith("https://en.wiktionary.org/"):
                parts.append(f'<a href="{escape(addr)}">{label} · Wiktionary ↗</a> ')
        parts.append("</article>")
    (OUT / "compare.html").write_text("".join(parts))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = payload("Lafz-web-preview.html")
    assert d["profile"] == "web"
    heads, examples = collect(d)
    links = align(heads, d["notes"])
    lines("links", links)
    good = [r for r in links if r["shared"] and not r["gender_conflict"]]
    print(
        "POS links",
        len(links),
        "exact gloss component",
        len(good),
        "gender flags",
        sum(r["gender_conflict"] for r in links),
    )
    print(
        "unique linked POS pairs",
        len({(r["ur"], r["hi"]) for r in links}),
        "also overlapping",
        len({(r["ur"], r["hi"]) for r in good}),
    )
    groups = grouped(examples)
    # Reserve *all* unambiguous parallel English labels. The native
    # sentences can differ even when their English translations coincide.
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
    review_rows = []
    for l, t in OTHER.items():
        gaps = Counter(
            field
            for row in good
            for field in row[t + "_fields"]
            if field not in row[l + "_fields"]
        )
        print("missing", l, gaps)
        rows = [engine.convert(l, item) for item in examples[l].values()]
        lines("candidates-" + l, rows)
        print(
            l,
            len(rows),
            "complete",
            sum(bool(r["draft"]) for r in rows),
            Counter(x[3] for r in rows for x in r["trace"]),
        )
        comparisons = []
        for en in sorted(held):
            result = engine.convert(l, groups[l][en][0])
            ref = groups[t][en][0]["text"]
            comparisons.append(
                dict(
                    **result,
                    ref=ref,
                    ref_source=groups[t][en][0]["source"],
                    equal=bool(result["draft"])
                    and tokens(t, result["draft"]) == tokens(t, ref),
                )
            )
        review_rows.extend(r for r in comparisons if r["draft"])
        lines("check-" + l, comparisons)
        print(
            "paired",
            len(held),
            "attempted",
            sum(bool(r["draft"]) for r in comparisons),
            "agree",
            sum(r["equal"] for r in comparisons),
        )
        native = {w for r in examples[t].values() for w in tokens(t, r["text"])}
        facing = {w for r in rows if r["draft"] for w in tokens(t, r["draft"])}
        additional = (facing - native) & heads[t].keys()
        print("new target spellings in drafts only", len(additional))
        # Tighter check with equivalent supplied token readings.
        comparable = [
            r
            for r in comparisons
            if r["roman"]
            and ROM.findall(reading(r["roman"]))
            == ROM.findall(reading(groups[t][r["en"].strip()][0]["roman"]))
        ]
        print(
            "same Roman sequence",
            len(comparable),
            "attempted",
            sum(bool(r["draft"]) for r in comparable),
            "agree",
            sum(r["equal"] for r in comparable),
        )

    review(review_rows)
    assert all(engine.choose(l, w, "")[0] is None for l in OTHER for w in RISK[l])
    assert engine.choose("hi", "आम", "ām")[0] is None
    assert engine.choose("ur", "فہرست", "fihrist")[0] == "फ़ेहरिस्त"


if __name__ == "__main__":
    main()
