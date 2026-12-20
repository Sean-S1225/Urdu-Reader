"""Conservative consistency screen inspired by Platts, preface vi–vii.

This is a lossy comparison alphabet, never a transliterator or text replacement.
Keep long vowel carriers, retroflexes and aspiration. Short vowels are often
not written in Urdu. Some distinctions are deliberately left unresolved.
"""
import re
import unicodedata as ud

UR = dict(
    zip(
        "بپتٹثجچحخدڈذرڑڙزژسشصضطظعغفقکگلمںن",
        [
            "b",
            "p",
            "t",
            "ṭ",
            "s",
            "j",
            "c",
            "h",
            "X",
            "d",
            "ḍ",
            "z",
            "r",
            "ṛ",
            "ṛ",
            "z",
            "Z",
            "s",
            "S",
            "s",
            "z",
            "t",
            "z",
            "'",
            "G",
            "f",
            "q",
            "k",
            "g",
            "l",
            "m",
            "n",
            "n",
        ],
        strict=True,
    )
)
UR.update(
    {
        "ا": "A",
        "آ": "A",
        "ی": "Y",
        "ے": "Y",
        "و": "W",
        "ہ": "h",
        "ھ": "h",
        "ء": "'",
        "ؤ": "W",
        "ئ": "Y",
        "ۃ": "t",
    }
)
HI = {
    "क": "k",
    "ख": "kh",
    "ग": "g",
    "घ": "gh",
    "ङ": "n",
    "च": "c",
    "छ": "ch",
    "ज": "j",
    "झ": "jh",
    "ञ": "n",
    "ट": "ṭ",
    "ठ": "ṭh",
    "ड": "ḍ",
    "ढ": "ḍh",
    "ण": "n",
    "त": "t",
    "थ": "th",
    "द": "d",
    "ध": "dh",
    "न": "n",
    "प": "p",
    "फ": "ph",
    "ब": "b",
    "भ": "bh",
    "म": "m",
    "य": "Y",
    "र": "r",
    "ल": "l",
    "व": "W",
    "श": "S",
    "ष": "S",
    "स": "s",
    "ह": "h",
    "ं": "n",
    "ँ": "n",
    "ा": "A",
    "आ": "A",
    "ी": "Y",
    "ई": "Y",
    "े": "Y",
    "ै": "Y",
    "ए": "Y",
    "ऐ": "Y",
    "ू": "W",
    "ऊ": "W",
    "ो": "W",
    "ौ": "W",
    "ओ": "W",
    "औ": "W",
    "ृ": "r",
    "ऋ": "r",
    "ः": "h",
    "अ": "",
    "इ": "",
    "उ": "",
    "ि": "",
    "ु": "",
    "्": "",
    "़": "",
    "क़": "q",
    "ख़": "X",
    "ग़": "G",
    "ज़": "z",
    "ड़": "ṛ",
    "ढ़": "ṛh",
    "फ़": "f",
}
ROM = dict(zip("bptṭjcdḍzrṛsfqkglmnh", "bptṭjcdḍzrṛsfqkglmnh"))
ROM.update(
    {
        "ā": "A",
        "ī": "Y",
        "e": "Y",
        "y": "Y",
        "ū": "W",
        "o": "W",
        "w": "W",
        "ẉ": "W",
        "v": "W",
        "a": "",
        "i": "",
        "u": "",
        "ŏ": "",
        "ĭ": "",
        "ŭ": "",
        "ă": "",
        "ṅ": "n",
        "ṇ": "n",
        "ñ": "n",
        "ṃ": "n",
        "ṁ": "n",
        "ć": "c",
        "č": "c",
        "ś": "S",
        "ṣ": "S",
        "ḥ": "h",
        "ẓ": "z",
        "ṡ": "s",
        "ș": "s",
        "ʻ": "'",
        "‘": "'",
        "’": "'",
        "ʼ": "'",
        "'": "'",
        "ʿ": "'",
        "ʾ": "'",
    }
)


def tokens(text, alphabet):
    out = []
    for ch in text:
        if ch in alphabet:
            out.append(alphabet[ch])
        elif ch in " -‐‑\u200c\u200d":
            continue
        else:
            return None
    return "".join(out)


def urdu(text):
    text = ud.normalize("NFKC", text).strip().translate(str.maketrans("يكهىة", "یکہیۃ"))
    text = re.sub("[\u0640\u064b-\u065f\u0670]", "", text)
    return tokens(text, UR)


def devanagari(text):
    text = ud.normalize("NFD", text.strip())
    for ch in "क़ख़ग़ज़ड़ढ़फ़":
        text = text.replace(ud.normalize("NFD", ch), ch)
    return tokens(text, HI)


def roman(text):
    text = ud.normalize("NFD", text.strip().lower())
    text = re.sub(
        r"([kg])[\u035f\u0332\u0331]+h[\u0332\u0331]*",
        lambda m: "X" if m[1] == "k" else "G",
        text,
    )
    text = ud.normalize("NFC", text)
    text = (
        text.replace("sh", "S").replace("zh", "Z").replace("au", "W").replace("ai", "Y")
    )
    return tokens(text, {**ROM, **{k: k for k in "SGZXYW"}})


def comparable(s):
    if not s:
        return set()
    # Some readers represent a nasal before a labial with m, others with n.
    s = re.sub(r"m(?=[pb])", "n", s)
    s = re.sub(r"(.)\1+", r"\1", s)
    choices = {s}
    if s.startswith("A"):
        choices.add(s[1:])
    for v in list(choices):
        if v.endswith("h"):
            choices.add(v[:-1])
    return {v for v in choices if v}


def check(u, r="", n=""):
    """Classify every available independent cue. A conflict always requires review."""
    uk = urdu(u)
    evidence = {}
    for name, text, func in [("roman", r, roman), ("nagari", n, devanagari)]:
        if not text:
            continue
        other = func(text)
        if not uk or not other:
            result = "unknown"
        elif comparable(uk) & comparable(other):
            result = "compatible"
        else:
            result = "conflict"
        evidence[name] = [other, result]
    states = [x[1] for x in evidence.values()]
    return {
        "urdu": uk,
        "cues": evidence,
        "status": (
            "conflict"
            if "conflict" in states
            else "unknown"
            if not states or "unknown" in states
            else "compatible"
        ),
    }
