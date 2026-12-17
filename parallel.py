"""Separate concordance. Retain direct Tatoeba translations and both authors."""
import bz2, json
from companions import REPORT
from build import sources, source


def read(filename):
    filename += ".tsv.bz2"
    config = sources["tatoeba"]
    sources[filename] = dict(
        url=config["url"] + filename[:3] + "/" + filename,
        version=config["files"][filename],
    )
    with bz2.open(source(filename, filename), "rt") as f:
        for line in f:
            yield line.rstrip("\n").split("\t")


def collect():
    links = {lang: list(read("eng-" + lang + "_links")) for lang in ("urd", "hin")}
    want = {a for pairs in links.values() for a, b in pairs}

    def texts(l):
        return {
            r[0]: [r[0], r[2], r[3]]
            for r in read(l + "_sentences_detailed")
            if len(r) == 6
            and r[1] == l
            and (l != "eng" or r[0] in want)
            and r[3].strip() not in ("", "\\N", "-")
            and r[2].strip()
            and r[0].isdigit()
        }

    eng = texts("eng")
    local = {l: texts(l) for l in links}
    print(
        "Direct HI–UR links with both authors",
        sum(h in local["hin"] and u in local["urd"] for h, u in read("hin-urd_links")),
    )
    for lang, pairs in links.items():
        seen = set()
        for a, b in pairs:
            if a in eng and b in local[lang] and (a, b) not in seen:
                seen.add((a, b))
                yield [lang[:2], *local[lang][b], *eng[a]]
        print(lang, len(seen), "credited pairs of", len(pairs))


if __name__ == "__main__":
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "parallel.json").write_text(
        json.dumps(list(collect()), ensure_ascii=False)
    )
