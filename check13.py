"""Verify rank metadata, profile separation, coverage accounting and local review."""
import csv, json, zipfile, base64, gzip
from coverage13 import wikirows
from frequency import OUT, REPORT, LANG, ranks, news, norm
from english import translations
from audit import rows


def bank(path):
    with zipfile.ZipFile(path) as f:
        index = json.loads(f.read("index.json"))
        assert index["frequencyMode"] == "rank-based"
        values = {}
        for filename in f.namelist():
            if filename == "index.json":
                continue
            assert filename.startswith("term_meta_bank_")
            for word, tag, rank in json.loads(f.read(filename)):
                assert word not in values and tag == "freq" and rank >= 1
                values[word] = rank
        return values


def check():
    assert dict(ranks({"a": 8, "b": 8, "c": 7})) == {"a": 1, "b": 1, "c": 3}
    allowed = {}
    for l, name in LANG.items():
        stats = json.loads((REPORT / f"{l}-coverage.json").read_text())
        assert (
            sum(
                v
                for k, v in stats.items()
                if k.startswith("news_") and k != "news_types"
            )
            == stats["news"]
        )
        wiki = bank(OUT / f"frequency/{name}-Wikipedia-Frequency-1.zip")
        tokens = prior = 0
        for i, (w, c, d, r) in enumerate(wikirows(l), 1):
            if c != prior:
                assert prior == 0 or c < prior
                rank = i
            assert rank == r and 0 < d <= min(stats["articles"], c)
            if d >= 5 and r <= 100000:
                assert wiki.pop(w) == rank
                allowed[w] = [r, c, d]
            prior = c
            tokens += c
        assert not wiki and tokens == stats["tokens"]
        counts, _, _ = news(l)
        assert bank(OUT / f"community/{name}-News-Frequency-1.zip") == dict(
            ranks(counts)
        )
    for name in ["Lafz", "Lafz-web-preview"]:
        blob = (
            (OUT / f"{name}.html")
            .read_text()
            .split('id="data">', 1)[1]
            .split("</script>", 1)[0]
        )
        db = json.loads(gzip.decompress(base64.b64decode(blob)))
        assert db["frequency"]["کتاب"][0] == 188 and db["frequency"]["किताब"][0] == 1874
        assert all(allowed.get(k) == v for k, v in db["frequency"].items())
    with (REPORT / "platts.tsv").open() as f:
        sample = list(csv.DictReader(f, delimiter="\t"))
    assert len(sample) == 500 and all(r["excerpt"] for r in sample)
    assert len({(r["part"], r["page"]) for r in sample}) == 30
    assert sum(r["review"] == "plausible" for r in sample) == 6
    print("All ranks, corpus boundaries, coverage totals and Platts sample passed")


def additional():
    tables = {(t[0], t[4]) for t in translations("web") if t[3] == "hi"}
    free = set()
    with (REPORT / "freedict-additions.tsv").open("w") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow(
            ["English", "Hindi", "FreeDict source", "English head in Hindi tables"]
        )
        heads = {e for e, w in tables}
        for row in rows(OUT / "english/English-Hindi-FreeDict-1.zip"):
            en = row[0]
            for w in row[5][0].split(" · "):
                pair = en, norm("hi", w)
                if pair not in tables and pair not in free:
                    out.writerow([*pair, row[5][1]["content"]["content"], en in heads])
                free.add(pair)
    print(
        len(free),
        "FreeDict pairs",
        len(free - tables),
        "additional",
        len({e for e, w in free} - heads),
        "additional English heads",
    )


if __name__ == "__main__":
    check()
    additional()
