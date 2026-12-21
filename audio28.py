"""Offline pronunciation planning. No synthesis, credentials or network calls."""
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

from check14 import payload

ROOT = Path("reports/m28")
CMU_SHA = "81917843c7f44ce2b094ac63873c2c7a4cf802040792c455ba3ca406891c3d22"
ACCENTS = {"ur": ("ur-PK",), "hi": ("hi-IN",), "en": ("en-US", "en-GB")}


def clean(text):
    return unicodedata.normalize("NFC", " ".join(text.split()))


def uid(*fields):
    key = json.dumps(fields, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(key.encode()).hexdigest()[:32]


def cmu():
    data = (ROOT / "cmudict.dict").read_bytes()
    if hashlib.sha256(data).hexdigest() != CMU_SHA:
        raise ValueError("CMU data changed. Review release and license first.")
    if not (ROOT / "cmudict-LICENSE").is_file():
        raise ValueError("Missing local CMU license")
    phones = defaultdict(set)
    for line in data.decode().splitlines():
        token, reading = line.split("#", 1)[0].strip().split(" ", 1)
        phones[re.sub(r"\(\d+\)$", "", token)].add(reading.strip())
    return phones


def inventory(db):
    if db["profile"] != "web" or db["parallel"] or db["wiki"] or db["extra"]:
        raise ValueError("Expected public preview only")
    records = {}

    def add(kind, lang, text, source, roman="", ipa=()):
        text = clean(text)
        if not text:
            return
        key = kind, lang, text
        row = records.setdefault(key, {"sources": set(), "readings": defaultdict(set), "unlinked": set()})
        row["sources"].add(source)
        if roman:
            row["readings"][clean(roman)].update(ipa)
        else:
            row["unlinked"].update(ipa)

    for e in db["entries"]:
        if e["k"] not in {"Reader", "Hindi", "Terminology", "ExtendedUrdu", "ExtendedHindi"}:
            raise ValueError(e["k"])
        notes = db["notes"].get(str(e.get("notes")), {})
        for s in e["s"]:
            src = (e["k"], s["i"], s["u"])
            add("word", e["l"], e["w"], src, e["r"], (x[0] for x in notes.get("ipa", [])))
            for native, english, *_ in s["x"]:
                add("sentence", e["l"], native, src)
                add("sentence", "en", english, src)

    for en, pos, caption, lang, target, raw, roman, tags in db["tables"]:
        src = ("translation", en, pos, caption, lang, raw, tags)
        add("word", lang, target, src, roman)
        add("word", "en", en, src)
    return records


def clips(records, phones):
    for (kind, lang, text), data in sorted(records.items()):
        readings = data["readings"]
        for accent in ACCENTS[lang]:
            us = accent == "en-US" and kind == "word"
            options = sorted(phones.get(text.lower(), ())) if us else []
            variants = sorted(readings) or options or [""]
            for variant in variants:
                label = "roman" if readings else "cmu" if options else "unresolved"
                if kind == "sentence":
                    label = "context"
                pid = uid("pron-v1", kind, accent, text, label, variant)
                yield dict(id=pid, locale=accent, kind=kind, text=text,
                           evidence=label, reading=variant,
                           ipa=sorted(readings.get(variant, ())),
                           unassigned_ipa=sorted(data["unlinked"]),
                           alternatives=len(variants), status="pending review",
                           spelling_sources=sorted(data["sources"]))


def stats(rows):
    return {"items": len(rows), "characters": sum(len(x["text"]) for x in rows)}


def write(path, rows):
    with path.open("w", encoding="utf8") as f:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False), file=f)


def report(rows):
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("ID collision")
    pilot = []
    for accent in ("ur-PK", "hi-IN", "en-US", "en-GB"):
        for kind in ("word", "sentence"):
            group = [r for r in rows if (r["locale"], r["kind"]) == (accent, kind)]
            single = list({r["text"]: r for r in group}.values())
            ambiguous = [r for r in single if r["alternatives"] > 1]
            known = sum(r["evidence"] in ("roman", "cmu") for r in single)
            print(accent, kind, stats(single), stats(group), "multiple", len(ambiguous),
                  "reading evidence", known)
            by_id = sorted(group, key=lambda r: r["id"])
            if kind == "sentence":
                pick = sorted(group, key=lambda r: uid("sentence", r["text"]))[:50]
            else:
                special = {"پل", "میں", "کل", "فہرست", "फ़ेहरिस्त", "आम",
                           "record", "lead", "live", "read", "wind"}
                pick = [r for r in by_id if r["text"] in special]
                for cond in (lambda r: r["alternatives"] > 1,
                             lambda r: r["evidence"] == "unresolved",
                             lambda r: " " in r["text"]):
                    pick += [r for r in by_id if cond(r) and r not in pick][:35]
                pick += [r for r in by_id if r not in pick][:max(0, 200-len(pick))]
                pick = pick[:200]
            pilot.extend(pick)
    print("Expanded", stats(rows), "Pilot", stats(pilot))
    write(ROOT / "manifest.jsonl", rows)
    write(ROOT / "pilot.jsonl", pilot)


if __name__ == "__main__":
    report(list(clips(inventory(payload("Lafz-web-preview.html")), cmu())))
