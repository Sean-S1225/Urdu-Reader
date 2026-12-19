"""Audit the bilingual Apertium lexicon independently of the monolingual analyzer."""
import json, re
from collections import Counter
from xml.etree import ElementTree as ET
from pathlib import Path
from html import escape
from build import source, sources
from english import normalize
from coverage13 import inventory

BASE = "https://raw.githubusercontent.com/apertium/apertium-urd-hin/master/"


def pinned(name, remote, sha):
    sources[name] = dict(url=BASE + remote, version=sha)
    return source(name, "m14/" + name)


def pairs():
    path = pinned(
        "urd-hin.dix",
        "apertium-urd-hin.urd-hin.dix",
        "74cafe46742c4e3a03986ce9985433e18529668366ef8e48fd5184a1a11b2a0b",
    )
    root = ET.parse(path)
    names = {e.get("n"): e.get("c") for e in root.findall("./sdefs/sdef")}
    results = set()
    records = root.findall("./section/e")
    for e in records:
        p = e.find("p")
        if e.get("i") == "yes" or p is None:
            continue
        left, right = p.find("l"), p.find("r")
        if not all(ch.tag == "s" and not ch.tail for z in [left, right] for ch in z):
            continue
        u, h = normalize("ur", left.text or ""), normalize("hi", right.text or "")
        if not re.fullmatch("[ء-غف-يٹ-ۓ]+", u) or not re.fullmatch("[ऀ-ॣॱ-ॿ]+", h):
            continue

        def pos(z):
            return " · ".join(names.get(ch.get("n")) or ch.get("n") for ch in z)

        results.add((u, h, pos(left), pos(right), e.get("r", "both")))
    print(len(records), "source records", len(results), "distinct tagged rows")
    return sorted(results)


def measure(data):
    print(Counter(x[-1] for x in data))
    forward = {(u, h) for u, h, _, _, d in data if d != "RL"}
    reverse = {(u, h) for u, h, _, _, d in data if d != "LR"}
    assert ("کتب", "किताब") in forward and ("کتب", "किताब") not in reverse
    assert ("آم", "आम") in reverse and ("عام", "आम") in reverse
    for i, (l, pool) in enumerate([("ur", forward), ("hi", reverse)]):
        h, f, t = inventory(l)
        words = {p[i] for p in pool}
        print(
            l,
            "pairs",
            len(pool),
            "unique",
            len(words),
            "outside baseline",
            len(words - h - f - t),
        )
        ext = "ExtendedUrdu" if l == "ur" else "ExtendedHindi"
        with open("reports/extended/" + ext + ".jsonl") as src:
            tested = set()
            for row in map(json.loads, src):
                if row["kind"] != "sense" or "Generated" not in row["heading"]:
                    continue
                w = normalize(l, row["word"])
                other = normalize("hi" if l == "ur" else "ur", row["article"])
                tested.add((w, other) if i == 0 else (other, w))
            print(
                l,
                "generated pairs",
                len(tested),
                "corroborated spellings",
                len(pool & tested),
            )


def build():
    data = pairs()
    measure(data)
    license = pinned(
        "urd-hin.COPYING",
        "COPYING",
        "8ceb4b9ee5adedde47b31e975c1d90c73ad27b6b165a1dcd80c7c545eb65b903",
    ).read_text()
    html = (
        Path("site/crosswalk.html")
        .read_text()
        .replace("LICENSE_HERE", escape(license))
        .replace(
            "DATA_HERE", json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
        )
    )
    Path("artifacts/community/Apertium.html").write_text(html)


if __name__ == "__main__":
    build()
