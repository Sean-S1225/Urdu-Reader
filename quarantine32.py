"""Apply the same reviewed association policy to Lafz and new Reader archives."""
from pathlib import Path
import csv
from english import normalize
from review30 import SUSPECT

with Path(__file__).with_name("reviewed31.tsv").open() as f:
    GENDER = {
        r["word"]
        for r in csv.DictReader(f, delimiter="\t")
        if r["category"] == "Gender"
    }
# Conflicting Urdu head vs template labels in the pinned extract.
GENDER.update(
    "دیوار حیات فصل سمندر بین پھیلاو سزا نویس الرجی جمعرات بہاراں نشانی فرہنگ افطاری بانی".split()
)
PREFIX = {
    "دغا": "دعا",
    "قیدخانہ": "قید خاہ",
    "پرشنسا": "پررشنسا",
    **{w: w + "ی" for w in ("دہشت گردی", "مارونی", "سریانی", "دوست یاری")},
    **{w: w + "ہ" for w in ("گردوارہ", "مرثیہ")},
}


def suspect(l, word, form):
    if l == "hi":
        return word == "प्राण पखेरू उड़ जाना" and form.startswith("राण पखेरू ")
    if (
        word not in SUSPECT
        and word not in PREFIX
        and word not in ("لبھانا", "نبھانا", "دھمکی دینا")
    ):
        return False
    v = normalize(l, form)
    if word in SUSPECT:
        return v in SUSPECT[word]
    if word in PREFIX:
        return v.startswith(PREFIX[word])
    if word == "دھمکی دینا":
        return "دھمکی ک" in v
    return word in v


def keep(l, w, v, tag):
    return not (suspect(l, w, v) or (w in GENDER and tag == "direct plural"))


def screen(entries):
    hidden = links = 0
    for e in entries:
        if e["k"] not in ("Hindi", "Reader"):
            continue
        w = e["w"]
        if e["p"] == "noun" and w in GENDER and e.pop("grid", None):
            hidden += 1
        old = e["f"]
        e["f"] = [pair for pair in old if keep(e["l"], w, *pair)]
        links += len(old) - len(e["f"])
    return dict(hidden=hidden, links=links)


def pack(l, name, version):
    from reader14 import OUT, metadata, rows, write_banks

    src = OUT / f"{name}-Reader-{version}.zip"
    dest = OUT / f"{name}-Reader-{version+1}.zip"
    meta = metadata(src)
    meta.update(
        title=f"{name} Reader EN {version+1}",
        description=meta["description"]
        + " M32 review withholds suspect inflection links. Definitions unchanged.",
    )
    result = []
    removed = 0
    for r in rows(src):
        if r[2] == "non-lemma":
            retained = []
            for head, labels in r[5]:
                w = normalize(l, head)
                tags = []
                for label in labels:
                    good = [t for t in label.split(" / ") if keep(l, w, r[0], t)]
                    if good:
                        tags.append(" / ".join(good))
                if tags:
                    retained.append([head, tags])
                else:
                    removed += 1
            if not retained:
                continue
            r[5] = retained
        result.append(r)
    write_banks(result, meta, dest, str(version + 1))
    assert list(rows(dest)) == result
    print(dest, removed, "withdrawn targets")


if __name__ == "__main__":
    pack("ur", "Urdu", 7)
    pack("hi", "Hindi", 2)
