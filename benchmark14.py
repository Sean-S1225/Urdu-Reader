"""Fixed lookup probes. Count keys only. Never copy other dictionaries' text."""
import csv, hashlib, json, re
from collections import Counter, defaultdict
from pathlib import Path
from coverage13 import inventory
from frequency import norm
from english import translations
from editions import ROOT

PROBES = {
    "ur": {
        "common": "کتاب پانی آدمی گھر ماں دوست زندگی وقت شہر دنیا",
        "ambiguity": "آم عام عرض ارض دل کل پھر پر شیر شعر",
        "orthography": "كتاب کِتاب كہانی كيا یہ وہ ذمہدار ذمہ دار بےخبر بے خبر".replace(
            "ذمہ دار", "ذمہ_دار"
        ).replace("بے خبر", "بے_خبر"),
        "inflection": "کتابیں کتابوں لڑکوں لڑکے لڑکیاں کرسیاں گھروں لوگوں خوشبوئیں عورتوں",
        "verbs": "کرنا کیا کرتے کیجیے آنا آیا جائیں گے پڑھنا پڑھیں",
        "news": "حکومت عہدیداروں وزیر اعظم صدر پولیس انتخابات عدالت معیشت بحران",
        "technology": "انٹرنیٹ کمپیوٹر موبائل ویب سائٹ سافٹ_ویئر ای_میل مصنوعی_ذہانت الگورتھم ڈیٹا",
        "phrases": "خیال_رکھنا کام_کرنا یاد_آنا بات_کرنا نظر_آنا فیصلہ_کرنا مدد_کرنا ہاتھ_بٹانا دل_لگانا جان_دینا",
        "literature": "ساقی میخانہ ہجر وصال غزل نگاہ فراق انجمن شمع پروانہ",
        "rare / literary": "رقیب صبا قفس آشیانہ بادہ مژگاں رند چمن جنوں گلستاں",
    },
    "hi": {
        "common": "किताब पानी आदमी घर माँ दोस्त ज़िंदगी समय शहर दुनिया",
        "spelling and grammar": "किताबें लड़कों लड़कियाँ किया करेंगे मुलाकात मुलाक़ात ज़रूरी जरूरी हिंदी",
        "senses and phrases": "आम कल शेर विद्यालय स्कूल कृत्रिम_बुद्धिमत्ता ख़याल_रखना काम_करना इंटरनेट सरकार",
    },
    "en": {
        "polysemy": "main common mango light bank right book water school principal",
        "phrases": "artificial_intelligence take_care take_care_of look_after look_up thank_you good_morning as_well_as in_spite_of by_the_way",
        "modern": "internet mobile software website algorithm computer climate_change government election economy",
    },
}


def sam(w):
    return re.sub(
        r"""[ً-ٰٟۖ-ۭـ‌-‏﻿۔،؍؟!٬٫.,;:"'“”‘’()\[\]{}«»…\s]+""",
        "",
        w.translate(str.maketrans("يىئۓكهةۂأإٱؤ", "یییےکہہہاااو")),
    )


def lookup(w, keys):
    key = sam(w)
    if key in keys:
        return "exact"
    for ending, alts in [
        ("ییں", ["", "ی"]),
        ("یاں", ["ی"]),
        ("وں", ["ا", "ہ", ""]),
        ("یں", ["", "ی"]),
        ("ے", ["ا", "ہ"]),
        ("و", [""]),
    ]:
        if not key.endswith(ending):
            continue
        for x in alts:
            k = key[: -len(ending)] + x
            if len(k) >= 2 and k in keys:
                return "stem"
    if any(
        key.startswith(p) and len(key) > len(p) + 1 and key[len(p) :] in keys
        for p in ["بے", "بی", "نا"]
    ):
        return "prefix"
    return "-"


def build():
    raw = Path("../ReadUrdu-Devanagari-English/data/dictionary.json").read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == "67c9bf33f167c61006c070240e90b6801b655b77353faa4d050f642fc1103b68"
    )
    keys = {sam(w) for w in json.loads(raw)}
    print("Samajh normalized", len(keys))
    results = []
    for l in ["ur", "hi"]:
        h, f, t = inventory(l)
        orig = {
            (e.lower(), w) for e, _, _, lang, w, *_ in translations("web") if l == lang
        }
        new = {
            (e.lower(), w)
            for e, w, *_ in json.loads(
                (ROOT / ("english" + l.title() + ".json")).read_text()
            )
        }
        langs = lambda s: {e for e, _ in s}
        labels = lambda s: {w for _, w in s}
        print(
            l,
            "pairs / new / new en / new target / outside core+tables",
            len(new),
            len(new - orig),
            len(langs(new) - langs(orig)),
            len(labels(new) - labels(orig)),
            len(labels(new) - t - h - f),
        )
        optional = labels(new)
        for code in [l, "en"]:
            for topic, words in PROBES[code].items():
                scores = Counter()
                for word in words.split():
                    w = word.replace("_", " ")
                    if code == "en":
                        res = "table" if w in langs(orig) else "-"
                        alt = "link" if w in langs(new) else "-"
                    else:
                        n = norm(l, w)
                        res = (
                            "head"
                            if n in h
                            else "form"
                            if n in f
                            else "table"
                            if n in t
                            else "-"
                        )
                        alt = "link" if n in optional else "-"
                    rival = lookup(w, keys) if code == "ur" else "n/a"
                    results.append([code, l, topic, w, res, alt, rival])
                    scores.update([res, rival])
                print(code, l, topic, dict(scores))
    with Path("docs/lookup-probes.tsv").open("w") as out:
        csv.writer(out, delimiter="\t", lineterminator="\n").writerows(
            [
                [
                    "query language",
                    "target inventory",
                    "category",
                    "query",
                    "M13",
                    "edition",
                    "Samajh model",
                ],
                *results,
            ]
        )
    for code, l in [("ur", "ur"), ("hi", "hi"), ("en", "ur"), ("en", "hi")]:
        a = [x for x in results if x[:2] == [code, l]]
        print(
            code,
            l,
            len(a),
            *[dict(Counter(row[j] for row in a)) for j in [4, 5, 6]],
            "extra",
            sum(x[4] == "-" and x[5] == "link" for x in a),
            "only us",
            sum(x[4] != "-" and x[6] == "-" for x in a),
            "only them",
            sum(x[4] == "-" and x[6] != "-" for x in a)
        )


if __name__ == "__main__":
    build()
