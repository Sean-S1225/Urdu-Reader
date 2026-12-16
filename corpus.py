"""Independent dev split diagnostic. Raw UD lemmas and POS, no sense claims."""
import json, re, collections
from pathlib import Path


def prepare():
    seen = {c["surface"] for c in json.loads(Path("reports/cases.json").read_text())}
    pos = {"NOUN": "noun", "ADJ": "adj", "VERB": "verb"}
    targets = {}
    modern = {}
    expanded = dict(pos, ADV="adv", ADP="postp", SCONJ="conj")
    for line in next(Path("../UD_Urdu-UDTB").glob("*dev.conllu")).open():
        if line.startswith("# sent_id = "):
            ref = line.strip().split()[-1]
        f = line.split("\t")
        if (
            len(f) == 10
            and f[3] in expanded
            and f[1] not in seen
            and re.fullmatch("[ء-غف-يٹ-ۓ]+", f[1])
        ):
            modern.setdefault(
                (f[1], f[2], f[3]),
                dict(
                    surface=f[1],
                    lemma=f[2],
                    pos=expanded[f[3]],
                    source=ref + " #" + f[0],
                ),
            )
        if len(f) != 10 or f[3] not in pos:
            continue
        token, lemma = f[1:3]
        if token == lemma or token in seen or not re.fullmatch("[ء-غف-يٹ-ۓ]+", token):
            continue
        targets.setdefault(
            (token, lemma, pos[f[3]]),
            dict(surface=token, lemma=lemma, pos=pos[f[3]], source=ref + " #" + f[0]),
        )
    Path("reports/modern-dev.json").write_text(
        json.dumps(list(modern.values()), ensure_ascii=False)
    )
    Path("reports/dev.json").write_text(
        json.dumps(list(targets.values()), ensure_ascii=False)
    )


if __name__ == "__main__":

    def read(n):
        return json.loads(Path("reports/" + n + ".json").read_text())

    cases = read("dev")
    results = []
    for c, a, b in zip(cases, read("dev-norm"), read("dev-ur"), strict=True):

        def candidates(row):
            return {
                e["word"]
                for e in row["hits"]
                if any(c["pos"] in d[0] for d in e["defs"])
            }

        old, new = candidates(a), candidates(b)
        c.update(
            before=c["lemma"] in old,
            after=c["lemma"] in new,
            added=sorted(new - old),
            other=sorted(new - old - {c["lemma"]}),
        )
        results.append(c)
    for pos in ["all", "noun", "verb", "adj"]:
        subset = [r for r in results if pos in ("all", r["pos"])]
        print(
            pos,
            len(subset),
            "before",
            sum(r["before"] for r in subset),
            "after",
            sum(r["after"] for r in subset),
            "lost",
            sum(r["before"] and not r["after"] for r in subset),
            "extra same-pos analyses",
            sum(len(r["other"]) for r in subset),
        )
    print(
        "new matches",
        [(r["surface"], r["lemma"]) for r in results if r["after"] and not r["before"]][
            :20
        ],
    )
    print("other", [(r["surface"], r["other"]) for r in results if r["other"]][:15])
    Path("reports/diagnostic.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2)
    )
