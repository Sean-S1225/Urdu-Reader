"""Produce a self-contained offline reference from the sense inventories."""
import html, json
from pathlib import Path


def generate(root, packs):
    fields = "pack word pos gloss article source definition_method spelling_method url license source_id snapshot qualifiers source_spelling original_pos".split()
    data = []
    for pack in packs:
        with (root / (pack + ".jsonl")).open() as f:
            for record in map(json.loads, f):
                if record["kind"] == "sense":
                    data.append([record[k] for k in fields])
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    notice = html.escape(Path("raw/cldr/LICENSE").read_text())
    (root / "index.html").write_text(
        Path("provenance.html")
        .read_text()
        .replace("__NOTICE__", notice)
        .replace("__DATA__", payload)
    )
