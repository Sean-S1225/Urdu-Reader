"""Rank possible phrases by distinct source sentences. No induced glosses."""
import csv, json, re
from build import source, sources
from collections import defaultdict, Counter
from editions import ROOT
from frequency import norm, TOKEN
from coverage13 import inventory
from parallel import read

VERBS = {
    "ur": """کرنا کرتا کرتی کرتے کیا کی کیے کریں کرو کرنا کرنے کروں
ہونا ہوتا ہوتی ہوتے ہوا ہوئی ہوئے ہوں
لینا لیتا لیتی لیتے لیا لی لیے لیں لو لینے
دینا دیتا دیتی دیتے دیا دی دیے دیں دو دینے
رکھنا رکھتا رکھتی رکھتے رکھا رکھی رکھیں رکھو رکھنے
آنا آتا آتی آتے آیا آئی آئے آنے
جانا جاتا جاتی جاتے گیا گئی گئے جاؤ جانے""",
    "hi": """करना करता करती करते किया की किए करें करो करने करूँ
होना होता होती होते हुआ हुई हुए हूँ
लेना लेता लेती लेते लिया ली लिए लें लो लेने
देना देता देती देते दिया दी दिए दें दो देने
रखना रखता रखती रखते रखा रखी रखें रखो रखने
आना आता आती आते आया आई आए आने
जाना जाता जाती जाते गया गई गए जाओ जाने""",
}


def corroborate(l, lookup, wanted):
    import pyarrow.parquet as pq

    counts = Counter()
    docs = Counter()
    pattern = TOKEN[l].pattern
    # No skipping punctuation, newlines or intervening words.
    regex = re.compile(
        r"(?<![\w])("
        + pattern
        + r")(?=[ \t]+("
        + "|".join(map(re.escape, lookup))
        + r")(?![\w\u0900-\u0963\u064b-\u065f]))"
    )
    for i in range(2 if l == "hi" else 1):
        key = f"wiki_{l}_{i}"
        path = source(key, "-".join(sources[key]["url"].split("/")[-2:]))
        for batch in pq.ParquetFile(path).iter_batches(
            batch_size=256, columns=["text"]
        ):
            for text in batch.column(0).to_pylist():
                found = Counter()
                for a, b in regex.findall(text):
                    phrase = norm(l, a) + " " + lookup[b]
                    if phrase in wanted:
                        found[phrase] += 1
                counts.update(found)
                docs.update(found.keys())
    return counts, docs


def queue(l):
    lookup = {
        norm(l, v): norm(l, line.split()[0])
        for line in VERBS[l].splitlines()
        for v in line.split()
    }
    # Avoid especially frequent homographs of genitive markers, numerals and auxiliaries.
    for w in ["کی", "की", "دو", "दो", "ہوں", "हूँ"]:
        lookup.pop(w, None)
    stop = set(
        "کے کی کا کو سے میں پر نے اور ہے بھی تک وہ یہ تو جو اس نہیں نہ مت کیا اگر کیسے کیوں اب ہی کہ جب پھر कोई क्या कैसे कहाँ क्यों के की का को से में पर ने और है भी तक वह यह तो जो इस नहीं न मत अब ही कि जब फिर तुम".split()
    )
    evidence = defaultdict(dict)
    for r in read(("urd" if l == "ur" else "hin") + "_sentences_detailed"):
        if len(r) != 6 or r[3].strip() in ("", "\\N", "-") or not r[0].isdigit():
            continue
        seq = list(TOKEN[l].finditer(r[2]))
        for a, b in zip(seq, seq[1:]):
            if not r[2][a.end() : b.start()].isspace():
                continue
            first, second = norm(l, a[0]), norm(l, b[0])
            if second in lookup and len(first) > 1 and first not in stop:
                evidence[first + " " + lookup[second]][r[0]] = first + " " + second
    heads, forms, tables = inventory(l)
    heads.update(forms)
    links = Counter(
        w
        for e, w, *_ in json.loads(
            (ROOT / ("english" + l.title() + ".json")).read_text()
        )
    )
    stats = Counter()
    counts, docs = corroborate(
        l, lookup, {k for k, v in evidence.items() if len(v) >= 2}
    )
    with (ROOT / (l + "-phrases.tsv")).open("w") as out:
        writer = csv.writer(out, delimiter="\t")
        writer.writerow(
            [
                "candidate",
                "distinct sentences",
                "forms seen",
                "route",
                "example surface",
                "Tatoeba ID",
                "wiki occurrences",
                "wiki articles",
            ]
        )
        for phrase, ids in sorted(evidence.items(), key=lambda x: (-len(x[1]), x[0])):
            if len(ids) < 2:
                continue
            status = (
                "Reader"
                if phrase in heads
                else "English table"
                if phrase in tables
                else "edition"
                if links[phrase]
                else "unresolved"
            )
            stats[status] += 1
            writer.writerow(
                [
                    phrase,
                    len(ids),
                    len(set(ids.values())),
                    status,
                    next(iter(ids.values())),
                    next(iter(ids)),
                    counts[phrase],
                    docs[phrase],
                ]
            )
    print(l, stats)


if __name__ == "__main__":
    for l in ["ur", "hi"]:
        queue(l)
