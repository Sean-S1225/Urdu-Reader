"""Offline acceptance checks on generated files."""
from pathlib import Path
from audit import rows
from build import normalize
from report import cases, data, score
from collections import defaultdict
import json, hashlib

assert (
    hashlib.sha256(
        next(Path("../UD_Urdu-UDTB").glob("*test.conllu")).read_bytes()
    ).hexdigest()
    == Path("test.sha256").read_text().strip()
)
bank = defaultdict(list)
for row in rows("artifacts/Urdu-Reader-2.zip"):
    bank[row[0]].append(row)
for group in bank.values():
    for r in group:
        for d in r[5]:
            if isinstance(d, list):
                assert any(t[2] != "non-lemma" for t in bank[d[0]])
for surface, lemma in [
    ("ممالک", "ملک"),
    ("انتخابات", "انتخاب"),
    ("کتابوں", "کتاب"),
    ("پڑھتی", "پڑھنا"),
    ("کیا", "کرنا"),
    ("گئی", "جانا"),
]:
    assert any(
        d[0] == lemma for r in bank[surface] for d in r[5] if isinstance(d, list)
    )
assert any(r[2] == "pron" for r in bank["کیا"])
assert normalize("ی ے ہ ھ ن ں ؤ ئ") == "ی ے ہ ھ ن ں ؤ ئ"
score()
for mode, results in data.items():
    assert len(results) == len(cases) == 115
    assert all(not r["hits"] for c, r in zip(cases, results) if c["lemma"] == "-")
    assert all(r["count"] <= 10 for r in results)
assert all(
    b["useful"] for a, b in zip(data["WTY-xxx"], data["Reader-xxx"]) if a["useful"]
)
assert data["Reader-ur"][47]["rank"] == 1
print(
    "Links, ambiguity, normalization, negative controls and baseline retention passed."
)
assert all(
    b["useful"]
    for a, b in zip(data["Reader2-norm"], data["Reader2-ur"], strict=True)
    if a["useful"]
)
for i, c in enumerate(cases):
    if c["surface"] == "کریں":
        assert not data["Reader2-norm"][i]["useful"]
        assert data["Reader2-ur"][i]["rank"] == 1
    if c["surface"] == "کتابوں":
        assert not any(e["word"] == "ک" for e in data["Reader2-ur"][i]["hits"])
