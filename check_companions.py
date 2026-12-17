"""Content boundaries for the local prototypes and conservative web preview."""
import base64, csv, gzip, json, re, zipfile
from collections import Counter
from companions import LANG, OUT, REPORT, rows
from distribution import allow
from examples import collect


def check_web(name, profile):
    blob = (OUT / name).read_text().split('id="data">', 1)[1].split("</script>", 1)[0]
    data = json.loads(gzip.decompress(base64.b64decode(blob)))
    assert data["profile"] == profile
    counts = Counter()
    for e in data["entries"]:
        allow(e["k"], profile)
        for s in e["s"]:
            assert (s["m"].startswith("AI-assisted")) == (e["k"] == "Editorial")
            assert not s["x"] or e["l"] == s["t"]
            counts[e["l"]] += len(s["x"])
    assert counts == {"ur": 717, "hi": 5153}
    if profile == "web":
        assert not data["parallel"]
    else:
        assert len(data["parallel"]) == 15713
        assert all(
            r[1].isdigit() and r[4].isdigit() and r[3] and r[6]
            for r in data["parallel"]
        )


def check_banks():
    with open("raw/iwn-linked.tsv") as f:
        direct = {
            (r["iwn_id"], r["english_gloss"].strip())
            for r in csv.DictReader(f, delimiter="\t")
            if r["type_link"] == "Direct"
        }
    for lang, name in LANG.items():
        examples = OUT / f"companions/{name}-Examples-1.zip"
        with (REPORT / f"{lang}-examples.jsonl").open() as file:
            for r, e, term in zip(
                map(json.loads, file), collect(lang), rows(examples), strict=True
            ):
                assert r == json.loads(json.dumps(e))
                assert term[0] == e["word"] and term[5][-2] == e["translation"]
                assert term[5][-1]["content"]["href"] == e["url"]
                assert (
                    "".join(
                        x if isinstance(x, str) else x["content"]
                        for x in term[5][1]["content"]["content"]
                    )
                    == e["text"]
                )
        path = OUT / f"community/{name}-Concepts-1.zip"
        with zipfile.ZipFile(path) as z:
            notice = json.loads(z.read("index.json"))["attribution"]
            assert "CC BY-NC-SA" in notice and "WordNet Release 3.0" in notice
        mango = []
        for row in rows(path):
            words, gloss, label = row[5]
            idx = label["content"]["content"].split()[1]
            assert (idx, gloss) in direct
            if row[0] in ("آم", "आम"):
                mango.append(words)
        assert "mango" in mango and ("ordinary" in mango) == (lang == "hi")
    path = OUT / "companions/Hindi-Reverse-1.zip"
    with zipfile.ZipFile(path) as z:
        assert (
            "GNU GENERAL PUBLIC LICENSE"
            in json.loads(z.read("index.json"))["attribution"]
        )
    with open("reports/hindi/freedict-review.tsv") as f:
        for r, (w, num, en, pos) in zip(
            rows(path), list(csv.reader(f, delimiter="\t"))[1:], strict=True
        ):
            assert (
                r[0] == w
                and r[5][0] == f"English headword · {en} ({pos})"
                and r[5][-1]["content"]["content"].endswith("entry " + num)
            )


if __name__ == "__main__":
    for pack in (
        "Editorial",
        "ReverseHindi",
        "ConceptsUrdu",
        "ConceptsHindi",
        "unknown",
    ):
        try:
            allow(pack, "web")
        except (KeyError, ValueError):
            pass
        else:
            raise AssertionError(pack)
    check_banks()
    check_web("Lafz.html", "local")
    check_web("Lafz-web-preview.html", "web")
    print("Companion data and website boundaries passed")
