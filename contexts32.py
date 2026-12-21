"""Build local concordance statistics without exporting corpus text."""
from collections import Counter, defaultdict
from pathlib import Path
import csv, json
from frequency import TOKEN, norm, source, sources
from review31 import rows
from audit31 import OUT as BASE

OUT = Path("reports/m32")
PRE = {
    "hi": "दो तीन चार पाँच पांच छह दस कई दोनों अनेक विभिन्न सभी कुछ बहुत सारे",
    "ur": "دو تین چار پانچ چھ دس کئی دونوں متعدد تمام مختلف",
}
POST = {"hi": "ने को का की के से पर में तक द्वारा", "ur": "نے کو کا کی کے سے پر میں تک"}
COP = {"hi": "हैं थे थीं गईं हुए", "ur": "ہیں تھے تھیں ہوئے"}


def cues(l, before, after):
    if before in PRE[l].split() or after in COP[l].split():
        yield "plural"
    if after in POST[l].split():
        yield "post"
    if before in ("एक", "ایک") and after in POST[l].split():
        yield "one"
    if before in ("हे", "اے", "ओ"):
        yield "address"


def collect(l):
    import pyarrow.parquet as pq

    targets = set()
    for r in rows(BASE / (l + "-rules.tsv")):
        targets.update([r["word"], r["prediction"], *r["reference"].split(" / ")])
    targets.update(r["word"] for r in rows("reviewed31.tsv") if r["lang"] == l)

    targets = {norm(l, t) for t in targets if TOKEN[l].fullmatch(t)}
    counts = defaultdict(Counter)
    contexts = defaultdict(list)
    for i in range(2 if l == "hi" else 1):
        key = f"wiki_{l}_{i}"
        path = source(key, "-".join(sources[key]["url"].split("/")[-2:]))
        for batch in pq.ParquetFile(path).iter_batches(
            batch_size=512, columns=["text", "id"]
        ):
            for page in batch.to_pylist():
                text = page["text"]
                seen = set()
                for m in TOKEN[l].finditer(text):
                    w = norm(l, m[0])
                    if w not in targets:
                        continue
                    counts[w]["tokens"] += 1
                    a, b = m.span()
                    left = text[max(0, a - 35) : a]
                    right = text[b : b + 35]
                    pre = (
                        left.split()[-1] if left.endswith(" ") and left.split() else ""
                    )
                    post = (
                        right.split()[0]
                        if right.startswith(" ") and right.split()
                        else ""
                    )
                    for cue in [
                        "docs",
                        *cues(l, norm(l, pre), norm(l, post.rstrip("।,،۔?!"))),
                    ]:
                        if (w, cue) in seen:
                            continue
                        seen.add((w, cue))
                        counts[w][cue] += 1
                        if len(contexts[w, cue]) < 4:
                            contexts[w, cue].append(
                                (page["id"], left[-22:] + w + right[:22])
                            )
        print(l, i, len(counts), flush=True)
    (OUT / (l + "-counts.json")).write_text(json.dumps(counts, ensure_ascii=False))
    with (OUT / (l + "-contexts.tsv")).open("w") as f:
        writer = csv.writer(f, delimiter="\t")
        for (w, cue), samples in sorted(contexts.items()):
            for doc, excerpt in samples:
                writer.writerow([w, cue, doc, " ".join(excerpt.split())])


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    for l in ["ur", "hi"]:
        collect(l)
