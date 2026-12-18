"""Separate encyclopedia and noncommercial news counts. No corpus text in outputs."""
import json, re, zipfile, subprocess, hashlib
from collections import Counter, defaultdict
from pathlib import Path
from functools import lru_cache
from build import source, sources
from english import normalize, LANG, OUT
from lexical import identifier

REPORT = Path("reports/m13")
TOKEN = {
    "ur": re.compile("[ء-غف-يٹ-ۓ][ء-غـ-ْٰ٘ٹ-ۓ\u200c\u200d]*"),
    "hi": re.compile("[अ-हक़-य़][ऀ-ॣॱ-ॿ\u200c\u200d]*"),
}
NEWS = {
    "hi": (
        "raw/hi-train.conllu",
        "532b682d47cdeb460bb665f1c66b2405d659153ab2f298c429f06ed45c016386",
        "Hindi-HDTB",
        "r2.16",
    ),
    "ur": (
        "../UD_Urdu-UDTB/ur_udtb-ud-train.conllu",
        "e4d84c015d102061db5c389be8091aa90f95df7516e75a5aeb36a65762dae5f6",
        "Urdu-UDTB",
        sources["udtb"]["version"],
    ),
}


@lru_cache(150000)
def norm(l, w):
    return normalize(l, w)


def wiki(l):
    import pyarrow.parquet as pq

    counts, docs = Counter(), Counter()
    articles = 0
    for i in range(2 if l == "hi" else 1):
        key = f"wiki_{l}_{i}"
        path = source(key, "-".join(sources[key]["url"].split("/")[-2:]))
        for batch in pq.ParquetFile(path).iter_batches(
            batch_size=512, columns=["text"]
        ):
            for text in batch.column(0).to_pylist():
                tokens = [norm(l, w) for w in TOKEN[l].findall(text)]
                counts.update(tokens)
                docs.update(set(tokens))
                articles += 1
    print(l, articles, counts.total(), len(counts), counts.most_common(6), flush=True)
    return counts, docs, articles


def news(l):
    path, pin, name, rev = NEWS[l]
    path = Path(path)
    if not path.exists() and l == "hi":
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "https://raw.githubusercontent.com/UniversalDependencies/UD_Hindi-HDTB/r2.16/hi_hdtb-ud-train.conllu",
                "-o",
                path,
            ],
            check=True,
        )
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path)
    counts, docs, types = Counter(), Counter(), defaultdict(Counter)
    seen = set()
    for line in path.open():
        if not line.strip():
            seen.clear()
        fields = line.split("\t")
        if len(fields) != 10 or not fields[0].isdigit():
            continue
        w, lemma, pos = fields[1:4]
        if not TOKEN[l].fullmatch(w):
            continue
        w = norm(l, w)
        counts[w] += 1
        if w not in seen:
            docs[w] += 1
        seen.add(w)
        types[w][norm(l, lemma), pos] += 1
    return counts, docs, types


def ranks(counts):
    last = None
    for i, w in enumerate(sorted(counts, key=lambda w: (-counts[w], w)), 1):
        if counts[w] != last:
            rank, last = i, counts[w]
        yield w, rank


def export(l, counts, docs, community=False):
    name = LANG[l]
    if community:
        _, _, tree, rev = NEWS[l]
        url = f"https://github.com/UniversalDependencies/UD_{tree}/tree/{rev}"
        notice = (
            "IIIT Hyderabad, Bhat et al., The Hindi/Urdu Treebank Project. UD "
            + tree
            + " training split. Normalized word counts and ranks. CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/"
        )
        title = name + " News · noncommercial"
    else:
        url = "https://huggingface.co/datasets/wikimedia/wikipedia"
        notice = f"{name} Wikipedia contributors via Wikimedia, 20231101.{l}. Normalized word counts and ranks. https://{l}.wikipedia.org/ · CC BY-SA https://creativecommons.org/licenses/by-sa/4.0/"
        title = name + " Wikipedia"
    directory = OUT / ("community" if community else "frequency")
    directory.mkdir(exist_ok=True, parents=True)
    path = directory / (
        name + ("-News" if community else "-Wikipedia") + "-Frequency-1.zip"
    )
    bank = [
        [w, "freq", rank]
        for w, rank in ranks(counts)
        if community or docs[w] >= 5 and rank <= 100000
    ]
    meta = dict(
        title=title + " · frequency 1",
        revision=identifier(bank),
        format=3,
        sourceLanguage=l,
        targetLanguage="en",
        author="Urdu Reader contributors",
        description="Token rank, lower is more frequent. Ties share rank. "
        + (
            "Training split, noncommercial."
            if community
            else "Top 100,000 ranks observed in at least five articles."
        ),
        attribution=notice,
        url=url,
        frequencyMode="rank-based",
    )
    with zipfile.ZipFile(path, "w") as z:

        def put(key, obj):
            z.writestr(
                zipfile.ZipInfo(key),
                json.dumps(obj, ensure_ascii=False),
                compress_type=8,
            )

        put("index.json", meta)
        for i in range(0, len(bank), 10000):
            put(f"term_meta_bank_{i//10000+1}.json", bank[i : i + 10000])
    subprocess.run(["node", "validate.cjs", path], check=True)
    print(path, len(bank), flush=True)


def build():
    REPORT.mkdir(exist_ok=True, parents=True)
    for l in LANG:
        c, d, n = wiki(l)
        with (REPORT / f"{l}-wiki.tsv").open("w") as f:
            for w, rank in ranks(c):
                print(w, c[w], d[w], rank, sep="\t", file=f)
        (REPORT / f"{l}-stats.json").write_text(
            json.dumps(dict(articles=n, tokens=c.total(), types=len(c)))
        )
        export(l, c, d)
        a, b, _ = news(l)
        export(l, a, b, True)


if __name__ == "__main__":
    build()
