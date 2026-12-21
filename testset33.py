"""Separate replay on distinct UD analyses, with repeated news sentences removed."""
from collections import Counter
from pathlib import Path
import csv, hashlib, json
from frequency import NEWS
from evaluate33 import OUT, clean
from morphology33 import baseline, predict, alternatives

PINS = {
    "hi": "ad5c21d8774847a3a0f5f4c1b85313222f8e5dda8874d6fde6880f9f46b02975",
    "ur": "2e498b206ade35230159654e210df7a1f429595d594396b4d3ba16b5e8cd4d0a",
}


def bundle(pos, f):
    num = {"Sing": "singular", "Plur": "plural"}.get(f.get("Number"))
    gender = {"Masc": "masculine", "Fem": "feminine"}.get(f.get("Gender"))
    case = {"Nom": "direct", "Acc": "oblique", "Voc": "vocative"}.get(f.get("Case"))
    if not num or not gender:
        return
    if pos == "verb":
        if f.get("Aspect") == "Perf" and f.get("VerbForm") == "Part":
            return "perfective " + gender + " " + num
    elif case:
        return case + " " + (gender + " " if pos == "adj" else "") + num


def replay(l):
    ud = Path("../UD_Urdu-UDTB")
    path = OUT / "hi-test.conllu" if l == "hi" else ud / "ur_udtb-ud-test.conllu"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PINS[l]
    seen = {
        line
        for file in [
            Path(NEWS[l][0]),
            Path("raw/hi-dev.conllu") if l == "hi" else ud / "ur_udtb-ud-dev.conllu",
        ]
        for line in file.open()
        if line.startswith("# text = ")
    }
    distinct = set()
    counts = Counter()
    skip = True
    with (OUT / (l + "-test.tsv")).open("w") as out:
        w = csv.writer(out, delimiter="\t")
        w.writerow("id lemma pos gender cell observed old new outcome".split())
        for line in path.open():
            if line.startswith("# sent_id = "):
                sid = line.strip().split(" = ")[1]
            if line.startswith("# text = "):
                skip = line in seen
                seen.add(line)
            f = line.rstrip().split("\t")
            if (
                skip
                or len(f) != 10
                or not f[0].isdigit()
                or f[3] not in ("NOUN", "ADJ", "VERB")
            ):
                continue
            pos = f[3].lower()
            feats = dict(z.split("=", 1) for z in f[5].split("|") if "=" in z)
            cell = bundle(pos, feats)
            if not cell:
                continue
            word = clean(l, f[2])
            obs = clean(l, f[1])
            g = feats["Gender"][0].lower()
            key = (word, pos, g, cell, obs)
            if key in distinct:
                continue
            distinct.add(key)
            params = (l, word, pos, g)
            old = baseline(*params)[1].get(cell)
            new = predict(*params)[1].get(cell)
            if not new:
                continue
            if old == new:
                outcome = "same-match" if new == obs else "same-disagreement"
            else:
                prefix = "added" if old is None else "changed"
                if new == obs:
                    outcome = prefix + "-match"
                elif old == obs:
                    outcome = "regression"
                elif obs in alternatives(*params).get(cell, set()):
                    outcome = prefix + "-alternative"
                else:
                    outcome = prefix + "-disagreement"
                w.writerow([sid, *key, old, new, outcome])
            counts[outcome] += 1
    print(l, counts)
    return counts


if __name__ == "__main__":
    (OUT / "test.json").write_text(json.dumps({l: replay(l) for l in PINS}, indent=2))
