"""Withdraw only the suspect lookup associations in the reviewed M26 source rows."""
from english import normalize

# Mismatched singular or duplicated final letter. Retain unrelated homographs.
SUSPECT = {
    head: set(forms.split())
    for head, forms in {
        "موتر": "موت موتو موتوں",
        "عرض": "عرخ عرخو عرخوں عرخیں",
        "دنگا": "دنگاا دنگاو دنگاوں دنگاے",
        "لیکھنی": "ندی ندیاں ندیو ندیوں",
        "ابکائی": "ابکائیی ابکائییاں ابکائییو ابکائییوں",
        "کھان": "کہان کہانو کہانوں کہانیں",
        "پوشیدگی": "پوشیدگیی پوشیدگییاں پوشیدگییو پوشیدگییوں",
        "داڑی": "ڈاڑی ڈاڑیاں ڈاڑیو ڈاڑیوں",
    }.items()
}


def screen(entries):
    removed = set()
    for e in entries:
        key = e["k"], e["w"]
        if key[0] == "Reader" and key[1] in SUSPECT:
            blocked = {w for w, _ in e["f"] if normalize("ur", w) in SUSPECT[key[1]]}
        elif key == ("Hindi", "प्राण पखेरू उड़ जाना"):
            blocked = {w for w, _ in e["f"] if w.startswith("राण पखेरू ")}
        else:
            continue
        removed.update((key, w) for w in blocked)
        e["f"] = [pair for pair in e["f"] if pair[0] not in blocked]
    return len(removed)
