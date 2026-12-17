"""Validate the generated archive against the pinned source and provenance index."""
import hashlib, json, zipfile
from collections import defaultdict
from hindi import normalize, REPORT, ZIP, TERM
from reader5 import mappings
from build import source
from audit import rows


def check():
    manifest = json.loads((REPORT / "manifest.json").read_text())
    assert hashlib.sha256(ZIP.read_bytes()).hexdigest() == manifest["sha256"]
    with zipfile.ZipFile(ZIP) as z:
        index = json.loads(z.read("index.json"))
        assert index["sourceLanguage"] == "hi" and index["targetLanguage"] == "en"
        assert "CC BY-SA 4.0" in index["attribution"]
    expected = set()
    for r in map(json.loads, source("hindi", "hi.jsonl").open()):
        if r["lang_code"] != "hi":
            continue
        urdu = tuple(sorted({w for w, _ in mappings(r)}))
        for s in r.get("senses", []):
            if s.get("glosses") and not (s.get("alt_of") or s.get("form_of")):
                expected.add(
                    (r["word"], r["pos"], s.get("id"), " › ".join(s["glosses"]), urdu)
                )
    terms = set()
    glosses = set()
    forms = set()
    senses = set()
    for row in map(json.loads, (REPORT / "Hindi.jsonl").open()):
        if row["kind"] == "form":
            assert set(row["target_ids"]) <= terms
            forms.add((row["surface"], row["lemma"]))
            continue
        assert row["definition_method"] == "source text" and row["source"] == "hindi"
        assert row["language"] == row["source_language"] == "hi"
        assert row["url"].endswith("#Hindi") and row["snapshot"] == manifest["snapshot"]
        assert row["sense_id"] not in senses, row["sense_id"]
        senses.add(row["sense_id"])
        terms.add(row["entry_id"])
        word = row["word"]
        assert normalize(row["article"]) == word and TERM.fullmatch(word)
        urdu = row["heading"].partition(" · Urdu ")[2]
        assert (
            row["article"],
            row["pos"],
            row["source_id"],
            row["gloss"],
            tuple(urdu.split(", ")) if urdu else (),
        ) in expected, row["source_id"]
        label = ", ".join(row["qualifiers"])
        glosses.add(
            (
                word,
                row["pos"],
                row["heading"],
                (f"({label}) " if label else "") + row["gloss"],
                row["url"],
            )
        )
    found = set()
    links = set()
    heads = set()
    keys = set()
    for word, reading, pos, rules, score, defs, *_ in rows(ZIP):
        keys.add(word)
        if pos == "non-lemma":
            links.update((word, target[0]) for target in defs)
        else:
            heads.add(word)
            found.update(
                (word, pos, defs[0], d, defs[-1]["content"]["href"]) for d in defs[1:-1]
            )
    assert (
        found == glosses
        and links == forms
        and all(target in heads for _, target in forms)
    )
    assert (len(heads), len(keys), len(senses), len(forms)) == tuple(
        manifest[k] for k in ("headwords", "keys", "senses", "forms")
    )
    mango = [x for x in found if x[0] == "आम"]
    assert any("mango" in x[3] and "Urdu آم" in x[2] for x in mango)
    assert not any("ordinary" in x[3] and "Urdu آم" in x[2] for x in mango)
    assert ("छात्रों", "छात्रा") not in forms
    print(
        "Verified Hindi source senses, Urdu mappings, archive, form destinations and metadata."
    )


if __name__ == "__main__":
    check()
