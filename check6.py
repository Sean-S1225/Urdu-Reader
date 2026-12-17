"""Reconcile both new packs, table evidence and the remaining optional supplement."""
from collections import Counter
from pathlib import Path
import json, csv, zipfile
from audit import rows
from lexical import identifier
from english import translations
from reader5 import write_banks


def senses(version, pack):
    return {
        r["sense_id"]: r
        for r in map(json.loads, open(f"reports/reader{version}/{pack}.jsonl"))
        if r["kind"] == "sense"
    }


def check():
    before = senses(5, "Editorial")
    after = senses(6, "Editorial")
    old = senses(5, "Reader")
    new = senses(6, "Reader")
    decisions = list(csv.DictReader(open("lexicon/replacements.tsv"), delimiter="\t"))
    removed = {d["sense"] for d in decisions if d["decision"] == "replace"}
    assert (
        len(before) == 296
        and len(removed) == 94
        and before.keys() - removed == after.keys()
    )
    assert all(before[k] == v for k, v in after.items())
    assert all(new[k] == v for k, v in old.items())
    assert all(
        r["definition_method"] in ("source text", "source table")
        and r["url"].startswith("https://en.wiktionary.org/wiki/")
        for r in new.values()
    )
    for group in [old, new, after]:
        print(
            len(group), "records", len({r["word"] for r in group.values()}), "headwords"
        )
    print(
        "New heads",
        len({r["word"] for r in new.values()} - {r["word"] for r in old.values()}),
    )
    print(
        "Retired",
        Counter(before[k]["definition_method"] for k in removed),
        len({before[k]["word"] for k in removed}),
        "spellings",
    )
    print(
        Counter(
            tuple(sorted(set(s.split("/")[0] for s in r["evidence"].split())))
            for r in decisions
        )
    )
    assert {r["pos"] for r in after.values() if r["word"] == "آن لائن"} == {"adv"}
    assert [r["gloss"] for r in after.values() if r["word"] == "خطاب"] == [
        "speech, address to an audience"
    ]
    assert any(r["word"] == "کوچ" and "coach" in r["gloss"] for r in after.values())
    assert not any(r["word"] == "پولیس" for r in after.values())
    included = {
        r["source_id"]: r for r in new.values() if r["source"] == "english_tables"
    }
    skip = set()
    for t in translations("web"):
        k = identifier(t)
        if k not in included:
            continue
        r = included.pop(k)
        en, pos, caption, l, w, raw, roman, tags = t
        assert (
            l == "ur"
            and w == r["word"]
            and r["gloss"] == en + (" · " + caption if caption else "")
        )
        skip.add(
            (
                w,
                " · ".join(filter(None, [raw, roman, tags])),
                en + " (" + pos + ")" + (" · " + caption if caption else ""),
            )
        )
    assert not included

    def keys(version):
        return {
            r[0]
            for pack in ("Reader", "Editorial")
            for r in rows(f"artifacts/Urdu-{pack}-{version}.zip")
        }

    assert not keys(5) - keys(6)
    path = Path("artifacts/english/Urdu-Table-Supplement-1.zip")
    if path.exists():
        original = list(rows(path))
        bank = [r for r in original if (r[0], *r[5][:2]) not in skip]
        print(
            "Omitted duplicate rows",
            len(original) - len(bank),
            "supplement keys",
            len({r[0] for r in bank}),
        )
        with zipfile.ZipFile(path) as z:
            meta = json.loads(z.read("index.json"))
        del meta["revision"]
        meta["title"] = meta["title"].removesuffix(" 1") + " 2"
        meta[
            "description"
        ] = "For Reader 6. Additional English table translations. Other senses for shared spellings are retained."
        write_banks(bank, meta, path.with_name("Urdu-Table-Supplement-2.zip"), "2")


if __name__ == "__main__":
    check()
