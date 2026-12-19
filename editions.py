"""Local, opt-in Wiktionary edition experiments. Preserve direction and revision."""
import bz2, csv, hashlib, json, re
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter, defaultdict
from urllib.parse import quote
from build import source
from english import normalize, translations
from coverage13 import wikirows

ROOT = Path("reports/m14")
PINS = {
    "ur": "d984933c7d7ed097125be14a5fc8d022f7f925856a33313c9bb2fb26ec17f532",
    "hi": "8948f2ff26ab12bd90821e0d13481fd8dd4b335af9cf9386a0715ba7a04b378d",
    "ar": "3884f48c106a778105e78338755c4f2c4847f88af7772ee48a2982de87d48fbb",
    "fa": "0c4b79ee20ec6b0d4e81652f7c5610a1fed422c486105cf55580c5622999c36c",
    "pa": "4bb44f1fd8045ec68a6d2789a3e157b2bdade4273fb00e4f6155511d46476a0a",
    "de": "dc999f6bd029fbe768d51eacd47fc034f57576d893636ff7d39eba3fbf9e56df",
    "fr": "d973cdf0cc9bb1cf53ff640f87a4e90c20edfb0b6dd6695e0b7cc06bf4c5e8b0",
}


def snapshot(l):
    from build import sources

    xml = l not in ("de", "fr")
    url = f"https://dumps.wikimedia.org/{l}wiktionary/latest/{l}wiktionary-latest-pages-articles.xml.bz2"
    if not xml:
        name = "Urdu" if l == "de" else "Hindi"
        url = f"https://kaikki.org/{l}wiktionary/{name}/kaikki.org-dictionary-{name}.jsonl"
    sources["edition_" + l] = dict(url=url, version=PINS[l])
    return source("edition_" + l, "m14/" + l + (".xml.bz2" if xml else ".jsonl"))


def pages(l):
    with bz2.open(snapshot(l)) as f:
        events = ET.iterparse(f, events=("start", "end"))
        _, root = next(events)
        for event, p in events:
            if event != "end" or not p.tag.endswith("}page"):
                continue
            if p.findtext("{*}ns") == "0":
                yield p.findtext("{*}title"), p.findtext(
                    "{*}revision/{*}text"
                ) or "", p.findtext("{*}revision/{*}id")
            root.clear()


def clean(s):
    s = re.sub(r"\[\[(?:[^\[\]|:]+\|)?([^\[\]:|]+)\]\]", r"\1", s)
    s = re.sub(r"<br\s*/?>", " ", s, flags=re.I).replace("'''", "").replace("''", "")
    return " ".join(s.split())


def valid(s):
    return 1 < len(s) < 1200 and not re.search(r"[{}\[\]<>=|]|https?://", s)


def forward(l, text):
    if l == "ur":
        block = re.search(r"(?ms)^== *انگریزی *== *$\n(.*?)(?=^==[^=]|\Z)", text)
    else:
        block = re.search(
            r"(?ms)^\{\{-en-\}\} *$\n(.*?)(?=^==[^=]|^\{\{-(?:hi|ur|fr|de)-\}\}|\Z)",
            text,
        )
    if not block:
        return
    pos = ""
    for line in block[1].splitlines():
        head = re.fullmatch(r"===\s*([^=]+?)\s*===", line.strip())
        if head:
            pos = clean(head[1])
        if not line.startswith("#") or line.startswith(("##", "#*", "#:")):
            continue
        # Only complete linked labels, no fragments extracted from sentences.
        line = re.sub(r"^#\s*(?:\{\{لب\|en\|[^{}]+\}\})?", "", line).strip()
        parts = re.split(r"[۔،,;।]+", line)
        for part in parts:
            m = re.fullmatch(r"\[\[([^|:\[\]#]+)\]\]", part.strip())
            if not m:
                continue
            w = normalize(l, m[1])
            if (
                re.fullmatch("[ء-غف-يٹ-ۓ ]+" if l == "ur" else "[ऀ-ॣॱ-ॿ ]+", w)
                and len(w) > 1
            ):
                yield w, pos if valid(pos) else ""


def mono(l, w, t):
    if l == "ur":
        if not re.fullmatch("[ء-ۓ ]+", w):
            return
        first = re.split(r"(?m)^==|^\[\[(?:Category|زمرہ):", t)[0]
        first = clean(first)
        if re.match(r"^اردو *[۔.] *محاورہ", first):
            g = re.sub(r"^اردو *[۔.] *محاورہ *", "", first)
        elif re.match(r"^\d+۔", first):
            g = first
        elif first.startswith(w + " - ("):
            g = first[len(w) + 3 :]
        else:
            return
        if valid(g) and re.search("[ٹ-ےا-ی]", g):
            yield "monoUr", g
    elif re.fullmatch("[ऀ-ॣॱ-ॿ ]+", w):
        if "=== शब्दसागर ===" in t and "{{हिन्दी}}" in t:
            section = t.split("=== शब्दसागर ===", 1)[1].strip()
            g = clean(re.split(r"\n(?:=|\[\[|\{\{)", section)[0])
            if (
                valid(g.replace("[", "(").replace("]", ")"))
                and "[[" not in g
                and g.startswith(w)
                and len(g) > len(w) + 9
            ):
                yield "sagar", g
        if "{{-hi-}}" in t:
            section = re.split(
                r"(?m)^==[^=]|^\{\{-[a-z]+-\}\}", t.split("{{-hi-}}", 1)[1]
            )[0]
            for line in section.splitlines():
                if not line.startswith(("# ", "'''परिभाषा'''")):
                    continue
                g = clean(line.lstrip("# ")).removeprefix("परिभाषा").strip(": ")
                if valid(g) and re.search("[अ-ह]", g):
                    yield "monoHi", g


def build():
    ROOT.mkdir(exist_ok=True, parents=True)
    groups = defaultdict(list)
    for l in ("ur", "hi"):
        counts = Counter()
        for word, t, rev in pages(l):
            counts["pages"] += 1
            if re.fullmatch("[A-Za-z][a-zA-Z '-]*", word):
                for w, p in dict.fromkeys(forward(l, t)):
                    groups["english" + l.title()].append([word, w, p, rev])
            else:
                for k, g in dict.fromkeys(mono(l, word, t)):
                    groups[k].append([normalize(l, word), g, word, rev])
        print(l, counts, flush=True)
    for l, key, lang in [("de", "german", "ur"), ("fr", "french", "hi")]:
        for r in map(json.loads, snapshot(l).open()):
            if r.get("lang_code") != lang:
                continue
            for s in r.get("senses", []):
                g = " › ".join(s.get("glosses", []))
                if valid(g) and not s.get("form_of"):
                    groups[key].append([normalize(lang, r["word"]), g, r["word"], ""])
    for k, items in groups.items():
        print(k, len(items), len({x[0] for x in items}), flush=True)
        (ROOT / (k + ".json")).write_text(json.dumps(items, ensure_ascii=False))
    for l in ["ar", "fa", "pa"]:
        headings = {
            "ar": r"==\s*\{\{اللغة\|أردية\}\}\s*==",
            "fa": "==اردو==",
            "pa": r"==\s*ਉਰਦੂ\s*==",
        }
        hits = defaultdict(list)
        n = 0
        for w, t, rev in pages(l):
            n += 1
            if re.search("[ء-ۓ]", w) and re.search("^" + headings[l] + " *$", t, re.M):
                hits["entries"].append([w, t, rev])
            for v in re.findall(r"\{\{(?:t\+?|tt|ترجمة)\|ur\|([^|{}\[\]]+)", t):
                if re.fullmatch("[ء-ۓ ]+", v):
                    hits["backlinks"].append([v, w, rev])
        if l in ("ar", "fa"):
            result = []
            for word, t, rev in hits["entries"]:
                section = re.split("^" + headings[l] + " *$", t, flags=re.M)[1]
                section = re.split(r"(?m)^==[^=]|^----", section)[0]
                for line in section.splitlines():
                    if not line.startswith("#") or line.startswith(("##", "#*", "#:")):
                        continue
                    g = clean(line[1:])
                    if re.search("[ء-ۓ]", g) and valid(g):
                        result.append([normalize("ur", word), g, word, rev])
            print(l, "direct", len(result), len(set(r[0] for r in result)), flush=True)
            (ROOT / f"{l}.json").write_text(json.dumps(result, ensure_ascii=False))
        print(l, n, {k: len(v) for k, v in hits.items()}, flush=True)
        (ROOT / f"{l}-audit.json").write_text(json.dumps(hits, ensure_ascii=False))


if __name__ == "__main__":
    build()
