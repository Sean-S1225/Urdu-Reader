"""Development diagnostics. Count surface/lemma/POS triples without scoring senses."""
import json
from pathlib import Path


def read(key):
    return json.loads(Path(f"reports/{key}.json").read_text())


def rank(case, lookup):
    for i, hit in enumerate(lookup["hits"], 1):
        if hit["word"] == case["lemma"] and any(
            case["pos"] in tags for tags, _ in hit["defs"]
        ):
            return i
    return 0


def compare(cases, mode):
    result = []
    for c, a, b in zip(read(cases), read(mode), read("Reader3-" + mode), strict=True):
        before, after = rank(c, a), rank(c, b)
        result.append(dict(**c, before=before, after=after))
    print(mode, len(result))
    for col in ["before", "after"]:
        print(
            col,
            "recovered",
            sum(bool(c[col]) for c in result),
            "first",
            sum(c[col] == 1 for c in result),
        )
    print(
        "lost",
        [(c["surface"], c["lemma"]) for c in result if c["before"] and not c["after"]],
    )
    print(
        "demoted",
        [
            (c["surface"], c["lemma"])
            for c in result
            if c["before"] == 1 and c["after"] != 1
        ],
    )
    Path("reports/comparison-" + mode + ".json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2)
    )


if __name__ == "__main__":
    compare("dev", "dev-ur")
    compare("modern-dev", "dev-modern")
