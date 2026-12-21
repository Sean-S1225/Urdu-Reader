"""Exact phrase check for multiword verb candidates omitted by single-token counts."""
import re, json
from collections import Counter
from pathlib import Path
from contexts32 import BASE, OUT, rows, source, sources
from frequency import NEWS


def scan():
    import pyarrow.parquet as pq

    candidates = set()
    for r in rows(BASE / "hi-rules.tsv"):
        if " " in r["word"]:
            candidates.update(
                [r["word"], r["prediction"], *r["reference"].split(" / ")]
            )
    phrases = sorted(w for w in candidates if re.fullmatch("[ऀ-ॿ ]+", w))
    pattern = re.compile(
        r"(?<![ऀ-ॿ])(?:"
        + "|".join(re.escape(w).replace(r"\ ", r"\s+") for w in phrases)
        + r")(?![ऀ-ॿ])"
    )
    counts = Counter(dict.fromkeys(phrases, 0))

    def count(text):
        if "पखेरू" in text:
            counts.update({" ".join(w.split()) for w in pattern.findall(text)})

    for path in [NEWS["hi"][0], "raw/hi-dev.conllu"]:
        for line in Path(path).open():
            if line.startswith("# text = "):
                count(line)
    for i in range(2):
        key = f"wiki_hi_{i}"
        path = source(key, "-".join(sources[key]["url"].split("/")[-2:]))
        for batch in pq.ParquetFile(path).iter_batches(
            batch_size=512, columns=["text"]
        ):
            for text in batch.column(0).to_pylist():
                count(text)
    print(counts)
    (OUT / "phrases.json").write_text(json.dumps(counts, ensure_ascii=False))


if __name__ == "__main__":
    scan()
