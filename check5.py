"""Fail closed on mixed sources, broken links, stale packs or lost Reader 4 keys."""
import hashlib, json, zipfile
from collections import Counter
from reader5 import archive, REPORT, ROOT, NAMES, mappings
from audit import rows
from build import source
from compare import read


def check_history():
    baseline = ROOT / "Urdu-Reader-4.zip"
    assert (
        hashlib.sha256(baseline.read_bytes()).hexdigest()
        == "02dc32e9dfb2f85f53ce14486bf46cc8c7c7a13c608471accb8563d2b0c5f6ea"
    )

    def inventory(path):
        words = set()
        forms = set()
        for r in rows(path):
            if r[2] == "non-lemma":
                forms.update((r[0], ref[0]) for ref in r[5])
            else:
                words.add(r[0])
        assert all(w in words for _, w in forms)
        return words, forms

    before, links = inventory(baseline)
    after = set()
    for pack in NAMES:
        heads, refs = inventory(archive(pack))
        links -= refs
        after.update(heads)
    assert not links and not before - after, (links, before - after)
    print(
        len(after), "distinct headwords across all packs,", len(after - before), "new"
    )


def verify():
    check_history()
    manifest = read("reader5/manifest")
    originals = set()
    counts = Counter()
    for name in NAMES:
        assert (
            hashlib.sha256(archive(name).read_bytes()).hexdigest()
            == manifest[name]["sha256"]
        )
        with zipfile.ZipFile(archive(name)) as z:
            meta = json.loads(z.read("index.json"))
            assert meta["title"] == NAMES[name]
            if name == "Terminology":
                assert open("raw/cldr/LICENSE").read() in meta["attribution"]
        labels = set()
        ids = set()
        entries = set()
        for item in map(json.loads, (REPORT / (name + ".jsonl")).open()):
            if item["kind"] == "form":
                assert set(item["target_ids"]) <= entries
                continue
            entries.add(item["entry_id"])
            assert item["sense_id"] not in ids
            ids.add(item["sense_id"])
            assert item["source_id"] and item["snapshot"] and item["license"]
            method = item["definition_method"]
            counts[name, method] += 1
            if name == "Reader":
                assert method == "source text" and item["source"] in ("kaikki", "hindi")
                originals.add(
                    (
                        item["source"],
                        item["source_id"],
                        item["article"],
                        item["word"],
                        item["gloss"],
                    )
                )
            elif name == "Editorial":
                assert method.startswith("AI-assisted")
            else:
                assert item["source"] == "cldr" and method == "parallel label"
            label = ", ".join(item["qualifiers"])
            labels.add(
                (
                    item["word"],
                    item["pos"],
                    (f"({label}) " if label else "") + item["gloss"],
                )
            )
        rendered = set()
        for row in rows(archive(name)):
            if row[2] == "non-lemma":
                continue
            assert ("AI-assisted" in str(row[5][-1])) == (name == "Editorial")
            rendered.update((row[0], row[2], val) for val in row[5][1:-1])
        assert labels == rendered
        assert not read("reader5/misses-" + name)
    assert counts["Editorial", "AI-assisted adaptation"] == 48
    assert counts["Editorial", "AI-assisted original"] == 248
    assert counts["Terminology", "parallel label"] == 231
    # Independently compare every core sense against its exact source article.
    for key, file in [("kaikki", "ur.jsonl"), ("hindi", "hi.jsonl")]:
        for r in map(json.loads, source(key, file).open()):
            words = {r["word"]} if key == "kaikki" else dict(mappings(r))
            for s in r.get("senses", []):
                if not s.get("glosses"):
                    continue
                for w in words:
                    originals.discard(
                        (key, s.get("id"), r["word"], w, " › ".join(s["glosses"]))
                    )
    assert not originals, list(originals)[:2]
    scores = read("reader5/ranks")
    for k, old in scores["Baseline"].items():
        new = scores["Reader-Terminology-Editorial"][k]
        assert all(not a or b for a, b in zip(old, new, strict=True))
        if k != "cases":
            assert all(a != 1 or b == 1 for a, b in zip(old, new))
    print(counts)
    print(
        "Verified source text, isolation, metadata, destination integrity and installed lookup retention."
    )


if __name__ == "__main__":
    verify()
