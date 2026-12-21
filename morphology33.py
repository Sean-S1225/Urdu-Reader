"""Research morphology. No reference cells or corpus access at prediction time."""
from morphology26 import AGREEMENT, predict as baseline

# Productive final elements of agent nouns plus individually reviewed stems.
# Never generalize to every -ता (compare जूता) or every -या (compare रुपया).
AGENT_ENDINGS = (
    "कर्ता",
    "दाता",
    "नेता",
    "निर्माता",
    "विक्रेता",
    "विजेता",
    "अभिनेता",
    "वक्ता",
    "अधिवक्ता",
    "श्रोता",
    "अपहर्ता",
    "ज्ञाता",
    "भोक्ता",
    "क्रेता",
)
RETAIN_AA = frozenset(
    """
देवता परमात्मा राजा पिता युवा ख़ुदा भ्राता आक़ा भैया नाना मामा पापा फूफा जीजा
योद्धा मौसा ताया अभियोक्ता परदादा परनाना माफ़िया स्रष्टा
हुतात्मा बाबा काका व्याख्याता
""".split()
)
# These cases have competing attestations. Explicitly expose alternatives only
# to research clients, without changing the dictionary's search keys.
VARIABLE = {"hi": {"दादा", "चाचा"}, "ur": {"موقع", "ضلع", "مجمع"}}


def nominal(direct, oblique, plural, address):
    return {
        "direct plural": direct,
        "oblique singular": oblique,
        "oblique plural": plural,
        "vocative plural": address,
    }


def predict(lang, word, pos, gender=None):
    """Return one preferred surface per covered slot. Call alternatives for variants."""
    family, forms = baseline(lang, word, pos, gender)
    ur = lang == "ur"
    if pos == "adj" and ur and word == "نیا":
        return "adj-naya", {k: "نئی" if "feminine" in k else "نئے" for k in forms}
    if pos == "verb" and family == "habitual-only":
        stem = word[:-2]
        if stem.endswith(("ا", "آ") if ur else ("ा", "आ")):
            endings = "یا ئے ئی ئیں" if ur else "या ये यी यीं"
            forms.update(
                {
                    "perfective " + k: stem + s
                    for k, s in zip(AGREEMENT, endings.split())
                }
            )
            return "verb-aa", forms
    if pos != "noun" or gender not in ("m", "f"):
        return family, forms
    if not ur and gender == "m":
        if word in RETAIN_AA or word.endswith(AGENT_ENDINGS) or word in VARIABLE["hi"]:
            return "m-retained-aa", nominal(word, word, word + "ओं", word + "ओ")
        if word.endswith(("ी", "ि")):
            base = word[:-1] + "िय"
            return "m-i", nominal(word, word, base + "ों", base + "ो")
        if word.endswith(("ु", "ू")):
            base = word[:-1] + "ु"
            return "m-u", nominal(word, word, base + "ओं", base + "ओ")
    if ur and gender == "m" and word.endswith("ی"):
        return "m-ii", nominal(word, word, word + "وں", word + "و")
    if gender == "f":
        if not ur and word.endswith("ा") and not word.endswith("िया"):
            return "f-aa", nominal(word + "एँ", word, word + "ओं", word + "ओ")
        if ur and word.endswith("ا") and (not word.endswith("یا") or word == "دنیا"):
            return "f-aa", nominal(word + "ئیں", word, word + "ؤں", word + "ؤ")
    return family, forms


def alternatives(lang, word, pos, gender=None):
    """Return additional plausible spellings by slot, excluded from primary scoring."""
    family, _ = predict(lang, word, pos, gender)
    if pos == "noun" and gender == "m" and word in VARIABLE[lang]:
        if lang == "hi":
            other = baseline(lang, word, pos, gender)[1]
            return {k: {v} for k, v in other.items() if k != "vocative plural"}
        return {"oblique singular": {word + "ے"}}
    if family == "verb-aa" and lang == "hi":
        return {
            "perfective " + k: {word[:-2] + v}
            for k, v in zip(AGREEMENT[1:], ("ए", "ई", "ईं"))
        }
    return {}


if __name__ == "__main__":
    from morphology26 import audit
    from pathlib import Path
    from audit31 import clean

    out = Path("reports/m33/generated")
    out.mkdir(exist_ok=True, parents=True)
    for lang in ("hi", "ur"):
        for split in ("dev", "test"):
            audit(
                lang,
                split,
                generator=predict,
                output=out,
                standardize=clean,
                variants=alternatives,
            )
