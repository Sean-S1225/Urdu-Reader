"""Build an optional concordance of attested forms from pinned Wikipedia articles."""
import json, re
from pathlib import Path
import pyarrow.parquet as pq
from frequency import norm
from build import source, sources
from check14 import payload

ROOT = Path("reports/m15")


def concordance_entries(entries):
    """Reconstruct the original selection vocabulary independently of display policy."""
    from website import tables_by_id
    from paradigms import attach
    from quarantine32 import GENDER

    candidates = {
        i: dict(e)
        for i, e in enumerate(entries)
        if e["w"] in GENDER and e["p"] == "noun" and not e.get("grid")
    }
    attach(candidates, tables_by_id())
    return entries + list(candidates.values())


def select(l, targets):
    stop = "۔" if l == "ur" else "।"
    chars = "ء-غف-ۓ" if l == "ur" else "ऀ-ॣॱ-ॿ"
    sentence = re.compile(
        "(?:^|(?<="
        + stop
        + "))[ \\t]*(["
        + chars
        + "]["
        + chars
        + "  ،,\\u200c\\u200d-]{17,150}"
        + stop
        + ")",
        re.M,
    )
    best = {}
    for i in range(2 if l == "hi" else 1):
        key = f"wiki_{l}_{i}"
        path = source(key, "-".join(sources[key]["url"].split("/")[-2:]))
        for batch in pq.ParquetFile(path).iter_batches(batch_size=256):
            for page in batch.to_pylist():
                if not page["url"].startswith("https://" + l + ".wikipedia.org/wiki/"):
                    continue
                for text in sentence.findall(page["text"]):
                    words = text[:-1].strip().split()
                    if not 5 <= len(words) <= 22:
                        continue
                    tokens = [norm(l, w.strip("،,")) for w in words]
                    terms = targets.intersection(tokens)
                    terms.update(
                        targets.intersection(
                            a + " " + b for a, b in zip(tokens, tokens[1:])
                        )
                    )
                    if not terms:
                        continue
                    line = norm(l, text)
                    score = (abs(len(tokens) - 10), len(text))
                    for term in terms:
                        if (
                            " " + term + " "
                            not in " "
                            + line[:-1].replace("،", " ").replace(",", " ")
                            + " "
                        ):
                            continue
                        if term not in best or score < best[term][0]:
                            best[term] = (score, (l, page["id"], text, page["title"]))
        print(key, len(best), len(targets), flush=True)
    return sorted(set(x[1] for x in best.values()))


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True, parents=True)
    db = payload("Lafz.html")
    entries = concordance_entries(db["entries"])
    result = []
    for l in ("ur", "hi"):
        targets = {
            w
            for e in entries
            if e["l"] == l
            for group in e.get("grid", [])
            for _, a, b in group[3]
            for w in (a, b)
        }
        result.extend(select(l, targets))
    print(len(result))
    (ROOT / "wiki.json").write_text(json.dumps(result, ensure_ascii=False))
