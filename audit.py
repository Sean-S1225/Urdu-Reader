import json, zipfile, collections
from build import source, normalize


def rows(path):
    with zipfile.ZipFile(path) as z:
        for f in z.namelist():
            if f.startswith("term_bank_"):
                yield from json.loads(z.read(f))


if __name__ == "__main__":
    for path in (
        source("wty", "wty.zip"),
        "artifacts/Urdu-Reader.zip",
        "artifacts/Urdu-Reader-2.zip",
        "artifacts/Urdu-Reader-3.zip",
    ):
        data = list(rows(path))
        lex = [r for r in data if any(not isinstance(g, list) for g in r[5])]
        heads = {r[0] for r in lex}
        links = [g[0] for r in data for g in r[5] if isinstance(g, list)]
        print(
            path,
            len(data),
            len(set(r[0] for r in data)),
            len(lex),
            len(heads),
            len(links),
            sum(k in heads for k in links),
            sum(normalize(k) in heads for k in links),
        )
        print(collections.Counter(r[2].split()[0] if r[2] else "-" for r in lex))
        print(
            "multiword lex, links",
            sum(" " in r[0] for r in lex),
            sum(" " in r[0] for r in data) - sum(" " in r[0] for r in lex),
        )
        print("no grammar", sum(not r[3] for r in data))
        for word in [
            "کتابوں",
            "اچھی",
            "پڑھتا",
            "پڑھتے",
            "لڑکوں",
            "ہوا",
            "ہیں",
            "گئی",
            "میں",
        ]:
            print(
                word,
                [
                    str(r[5])[:95]
                    for r in data
                    if r[0] == word and isinstance(r[5][0], list)
                ],
            )
