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
for row in rows("artifacts/Urdu-Reader-3.zip"):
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

for surface, lemma in [
    ("ممالک", "مملکت"),
    ("بھیجا", "بھیجنا"),
    ("نکل", "نکلنا"),
    ("کارروائیاں", "کارروائی"),
]:
    assert any(
        d[0] == lemma for r in bank[surface] for d in r[5] if isinstance(d, list)
    )
for surface in ("ممالک", "انتخابات"):
    assert all(r[2] == "non-lemma" for r in bank[surface])
assert "death" not in str(bank["میچ"])
assert "nickel" not in str(bank["نکل"])
assert any(r[3] == "v" for r in bank["پونا"])
required = {"ممالک", "انتخابات", "بچوں", "اچھی", "کھاتے", "کریں"}
for c, old, new in zip(cases, data["Reader2-ur"], data["Reader3-ur"], strict=True):
    assert not old["useful"] or new["useful"], c["surface"]
    if c["surface"] in required:
        assert new["rank"] == 1, c["surface"]
assert required <= {c["surface"] for c in cases}
for mode, size in [("dev-ur", 495), ("dev-modern", 2119)]:
    results = json.loads(Path("reports/comparison-" + mode + ".json").read_text())
    assert len(results) == size
    assert all(not r["before"] or r["after"] for r in results)
    assert all(r["before"] != 1 or r["after"] == 1 for r in results)
print("Reader 3 ranking and development retention passed.")

from compare import read, rank
from zipfile import ZipFile

with ZipFile("artifacts/Urdu-Reader-3.zip") as old, ZipFile(
    "artifacts/Urdu-Reader-4.zip"
) as new:
    for name in old.namelist():
        if name != "index.json":
            assert old.read(name) == new.read(name)
    assert (
        Path("raw/cldr/LICENSE").read_text()
        in json.loads(new.read("index.json"))["attribution"]
    )

additions = read("reader4-inventory")
assert len(additions) == len({row[0] for row in additions}) == 465
for (surface, pos, value, src), result in zip(
    additions, read("Reader4-additions"), strict=True
):
    expected = value[0] if pos == "non-lemma" else surface
    assert result["hits"] and result["hits"][0]["word"] == expected, surface
    if pos != "non-lemma":
        assert any(
            pos in tags and value in gloss for tags, gloss in result["hits"][0]["defs"]
        ), surface
for old_hit, new_hit in zip(data["Reader3-ur"], data["Reader4-ur"], strict=True):
    assert old_hit["rank"] == new_hit["rank"]
for group, mode in [("dev", "dev-ur"), ("modern-dev", "dev-modern")]:
    pairs = [
        (rank(c, a), rank(c, b))
        for c, a, b in zip(
            read(group), read("Reader3-" + mode), read("Reader4-" + mode), strict=True
        )
    ]
    assert all(not a or (b and (a != 1 or b == 1)) for a, b in pairs)
    print(
        group,
        len(pairs),
        "Reader 4 matches",
        sum(bool(b) for a, b in pairs),
        "first",
        sum(b == 1 for a, b in pairs),
    )
print("Reader 4 additions, attribution and retention passed.")
