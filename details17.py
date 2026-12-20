"""Source-bound reading notes. Never project morphology or etymology across scripts."""
import base64, json, re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from build import source


def fonts():
    base = Path("artifacts/fonts17/node_modules/@fontsource")
    css = []
    notices = []
    for name, alias, script in [
        ("noto-nastaliq-urdu", "LafzUr", "arabic"),
        ("noto-naskh-arabic", "LafzNaskh", "arabic"),
        ("noto-sans-devanagari", "LafzHi", "devanagari"),
    ]:
        p = base / name
        font = p / "files" / f"{name}-{script}-400-normal.woff2"
        if not font.exists():
            raise FileNotFoundError(
                "Install the locked font packages first (docs/milestone17.md)"
            )
        notices.append(name + "\n" + (p / "LICENSE").read_text())
        encoded = base64.b64encode(font.read_bytes()).decode()
        css.append(
            "@font-face{font-family:"
            + alias
            + ";font-display:swap;src:url(data:font/woff2;base64,"
            + encoded
            + ") format('woff2')}"
        )
    return "\n".join(css), "\n\n".join(notices)


@lru_cache(1)
def inventory():
    index = {}
    for l in ["ur", "hi"]:
        with source("kaikki" if l == "ur" else "hindi", l + ".jsonl").open() as f:
            for r in map(json.loads, f):
                if r.get("lang_code") != l:
                    continue
                info = {}
                for s in r.get("sounds", []):
                    if s.get("ipa") and not s.get("note") and not s.get("raw_tags"):
                        info.setdefault("ipa", []).append(
                            [s["ipa"], ", ".join(s.get("tags", []))]
                        )
                    if s.get("audio") and s.get("ogg_url", "").startswith(
                        "https://upload.wikimedia.org/"
                    ):
                        info.setdefault("audio", s["audio"])
                et = r.get("etymology_text", "").strip()
                if "\n" in et:
                    # Flattened family trees interleave ancestor names and current headings.
                    et = next(
                        (
                            x
                            for x in reversed(et.splitlines())
                            if re.match(
                                r"^(Borrowed|Inherited|From |Learned borrowing|Derived|Calque|Ultimately|Uncertain|Probably|Possibly)",
                                x,
                            )
                        ),
                        "",
                    )
                if (
                    et
                    and len(et) <= 1400
                    and not any(
                        x in et
                        for x in ("{{", "[[", "Etymology tree", "verb set", "Category:")
                    )
                ):
                    info["origin"] = et
                for k in ("related", "derived"):
                    words = list(
                        dict.fromkeys(
                            x["word"]
                            for x in r.get(k, [])
                            if x.get("word")
                            and re.fullmatch(
                                "[ء-ۓ ]+" if l == "ur" else "[ऀ-ॿ ]+", x["word"]
                            )
                        )
                    )
                    if words:
                        info[k] = words[:12]
                if info:
                    for s in r.get("senses", []):
                        if s.get("id"):
                            index[l, r["word"], s["id"]] = info
    return index


def attach(entries):
    index = inventory()
    result = {}
    counts = Counter()
    for e in entries.values():
        if e["k"] not in ("Reader", "Hindi"):
            continue
        matches = [
            (s, index.get((e["l"], s["a"], s["i"]))) for s in e["s"] if s["t"] == e["l"]
        ]
        if (
            not matches
            or not matches[0][1]
            or not all(x == matches[0][1] for _, x in matches)
        ):
            continue
        sense, info = matches[0]
        if not sense["u"]:
            continue
        e["notes"] = len(result)
        result[str(e["notes"])] = dict(info, url=sense["u"], l=e["l"])
        counts.update((e["l"], k) for k in info)
    print("Reading notes", counts, flush=True)
    return result
