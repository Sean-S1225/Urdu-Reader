"""Strict whole-head and best excerpt scores, without dictionary correction."""
from pathlib import Path
import json, csv, hashlib
from benchmark16 import distance, letters, ur
from platts17 import OUT


def score():
    assert (
        hashlib.sha256(Path("raw/platts17.tsv").read_bytes()).hexdigest()
        == "9e68afc5ca5fd86cdce5d007fa21540a8c7731c6ff932ffff4accd7d2559f5da"
    )
    assert (
        hashlib.sha256((OUT / "fresh.json").read_bytes()).hexdigest()
        == "0162a0130018abc3aecaae15827687010bb4f18d5e57ed641b8db9f876f74543"
    )
    groups = {}
    for label, path in [
        ("original", "raw/platts15.tsv"),
        ("index", "raw/platts-heads.tsv"),
        ("fresh", "raw/platts17.tsv"),
    ]:
        groups[label] = {
            row[0]: row[1:] for row in csv.reader(open(path), delimiter="\t")
        }
    systems = {
        k: json.loads((OUT / (k + ".json")).read_text())
        for k in ("head", "aligned", "body", "thin")
    }
    old = json.loads(Path("reports/m16/eng+urd.json").read_text())
    systems["baseline"] = old
    assert len(groups["fresh"]) == 48 and set(groups["fresh"]) == set(
        json.loads((OUT / "fresh.json").read_text())
    )
    assert (
        len(set(groups["index"]) | set(groups["original"]) | set(groups["fresh"]))
        == 566
    )
    with (OUT / "scores.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(
            [
                "set",
                "engine",
                "count",
                "found",
                "exact line",
                "english texts",
                "letters",
                "edits",
                "exact passages",
            ]
        )
        for group, refs in groups.items():
            for k, rows in systems.items():
                if not set(refs) <= set(rows):
                    continue
                found = exact = edits = total = matches = passages = 0
                for i, (head, *rest) in refs.items():
                    obs = ur(rows[i])
                    found += (" " + ur(head) + " ") in (" " + obs + " ")
                    exact += ur(head) == obs
                    if k in ("body", "baseline") and rest:
                        target = letters(rest[0])
                        if group == "fresh" and len(target) < 10:
                            continue
                        d = distance(target, letters(rows[i]))
                        total += len(target)
                        edits += d
                        matches += int(d == 0)
                        passages += 1
                record = [
                    group,
                    k,
                    len(refs),
                    found,
                    exact,
                    passages,
                    total,
                    edits,
                    matches,
                ]
                print(*record)
                writer.writerow(record)
    return groups, systems


if __name__ == "__main__":
    score()
