"""Pair labels only by an exact CLDR identifier. Never pair search keywords."""
import hashlib, re, subprocess, tomllib
from pathlib import Path
from xml.etree import ElementTree as ET


def fetch():
    pins = tomllib.loads(Path("SOURCES.toml").read_text())["cldr"]
    root = Path("raw/cldr")
    root.mkdir(parents=True, exist_ok=True)
    for name, digest in pins["files"].items():
        path = root / name.replace("/", "-")
        if not path.exists():
            subprocess.run(
                ["curl", "-fLsS", pins["url"] + name, "-o", path], check=True
            )
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
    return root


def labels(root, lang):
    main = ET.parse(root / f"common-main-{lang}.xml")
    ann = ET.parse(root / f"common-annotations-{lang}.xml")
    for kind, group in (("language", "languages"), ("territory", "territories")):
        for node in main.findall(f"./localeDisplayNames/{group}/{kind}"):
            if not node.get("alt"):
                yield kind + "." + node.get("type"), node.text
    for node in main.findall('./units/unitLength[@type="long"]/unit'):
        form = node.find('unitPattern[@count="one"]')
        if form is not None and form.text.startswith("{0} "):
            yield "unit." + node.get("type"), form.text[4:]
    for node in ann.findall('./annotations/annotation[@type="tts"]'):
        yield "item." + node.get("cp"), node.text


def pairs(normalize):
    root = fetch()
    en = dict(labels(root, "en"))
    for key, w in labels(root, "ur"):
        if (
            key in en
            and re.fullmatch("[ء-غف-يٹ-ۓ ]+", w)
            and re.search("[a-zA-Z]", en[key])
        ):
            yield key, normalize(w), en[key]


if __name__ == "__main__":
    from build import normalize
    from audit import rows

    known = {normalize(r[0]) for r in rows("artifacts/Urdu-Reader-3.zip")}
    for k, w, e in pairs(normalize):
        if w not in known:
            print(k, w, e, sep="\t")
