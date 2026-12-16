"""Review candidates only. Build the local queue against Reader 2. Reader 3 resolves decisions separately."""
from build import source, normalize
from audit import rows
import json, collections, re, csv
from pathlib import Path

known = {normalize(r[0]) for r in rows("artifacts/Urdu-Reader-2.zip")}
train = next(Path("../UD_Urdu-UDTB").glob("*train.conllu"))
tokens = collections.Counter()
for line in train.open():
    fields = line.split("\t")
    if len(fields) == 10 and fields[3] in {
        "NOUN",
        "VERB",
        "ADJ",
        "ADV",
        "ADP",
        "SCONJ",
    }:
        tokens[normalize(fields[1])] += 1
candidates = collections.defaultdict(list)
for r in map(json.loads, source("hindi", "hi.jsonl").open()):
    if r["pos"] not in ("noun", "verb", "adj", "adv", "postp", "conj"):
        continue
    for form in r.get("forms", []):
        if "Urdu" not in form.get("tags", []):
            continue
        key = normalize(form["form"])
        if not re.fullmatch("[ء-غف-يٹ-ۓ]+", key):
            continue
        for sense in r["senses"]:
            if sense.get("form_of") or sense.get("alt_of") or not sense.get("glosses"):
                continue
            candidates[key].append(
                (r["word"], r["pos"], sense["glosses"][-1], sense.get("id", ""))
            )
new = candidates.keys() - known
print(
    "Hindi Urdu spellings",
    len(candidates),
    "unindexed",
    len(new),
    "observed in training",
    len(new & tokens.keys()),
)
with Path("reports/source-review.tsv").open("w") as out:
    writer = csv.writer(out, delimiter="\t")
    writer.writerow(
        ["surface", "train count", "Hindi source", "POS", "candidate gloss", "sense id"]
    )
    for k in sorted(new & tokens.keys(), key=lambda x: (-tokens[x], x)):
        for row in candidates[k]:
            writer.writerow([k, tokens[k], *row])
