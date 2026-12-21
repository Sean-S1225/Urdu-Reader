"""Screen phrasebook candidates and count hits locally. No publishing or audio."""
from collections import Counter
from hashlib import sha256
import csv, json, re
from bs4 import BeautifulSoup
from check14 import payload
from audit31 import clean
from frequency import TOKEN
from evaluate33 import OUT
from review31 import rows

PAGES = {
    "hi": (
        "Hindi",
        5347102,
        "4e16d6de6240f9806a746523e1ad152f608df442250a820d4e9e76db483b89b8",
    ),
    "ur": (
        "Urdu",
        5320526,
        "5b3f97c5baa569709cc651100352bbda3f87e1a84a7a290fef0a4a229a37d99a",
    ),
}


def pairs(soup):
    for dd in soup.select("dd"):
        dt = dd.find_previous_sibling("dt")
        if dt:
            yield dt.get_text(" ", strip=True), dd.get_text(" ", strip=True)
    for table in soup.select("table.wikitable"):
        trs = table.select("tr")
        if not trs or [t.get_text(strip=True) for t in trs[0].select("th")][:2] != [
            "English",
            "Hindi",
        ]:
            continue
        for row in trs[1:]:
            cells = row.select("td")
            if len(cells) >= 2:
                yield tuple(c.get_text(" ", strip=True) for c in cells[:2])


def key(l, t):
    return " ".join(clean(l, v) for v in TOKEN[l].findall(t))


def candidate(l, en, text):
    if not re.search("[A-Za-z]", en) or re.search(r"[/_…]|\.\.\.", text + en):
        return ""
    # Keep only uninterrupted native-script phrases. Preserve raw text for review.
    t = re.split(r"[A-Za-z(（—]", text, 1)[0].strip(" :–-")
    if not 3 <= len(key(l, t).split()) <= 18 or re.search(
        r"[^\s،؟۔!?.,’\u200c\u200dء-ۓऀ-ॿ।]", t
    ):
        return ""
    return t


def assess(l, local):
    name, revision, pin = PAGES[l]
    data = (OUT / (l + "-phrase.html")).read_bytes()
    if sha256(data).hexdigest() != pin:
        raise ValueError(
            "Page changed. Recheck layout and attribution before refreshing the pin."
        )
    url = f"https://en.wikivoyage.org/w/index.php?title={name}_phrasebook&oldid={revision}"
    wiki = {
        key(l, x[0])
        for e in local["entries"]
        if e["l"] == l
        for s in e["s"]
        for x in s["x"]
    }
    tatoeba = {key(l, s[2]) for s in local["parallel"] if s[0] == l}
    existing = wiki | tatoeba | {key(l, r[2]) for r in local["wiki"] if r[0] == l}
    pool = {}
    for en, text in pairs(BeautifulSoup(data, "html.parser")):
        t = candidate(l, en, text)
        if t:
            pool.setdefault(key(l, t), (t, en, text))
    with (OUT / (l + "-candidates.tsv")).open("w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(
            [
                "candidate",
                "prompt",
                "original field",
                "overlap",
                "source",
                "credit",
                "license",
                "status",
            ]
        )
        for k, (t, en, original) in pool.items():
            w.writerow(
                [
                    t,
                    en,
                    original,
                    k in existing,
                    url,
                    "Wikivoyage contributors",
                    "https://creativecommons.org/licenses/by-sa/4.0/",
                    "automatic extraction, review required",
                ]
            )
    voc = [
        r
        for r in rows("reports/m31/" + l + "-rules.tsv")
        if r["cell"] == "vocative plural"
    ]
    result = dict(
        candidates=len(pool),
        new=len(pool.keys() - existing),
        tatoeba=len(tatoeba),
        disputed_vocatives=len(voc),
    )
    for label, texts in [("phrasebook", pool), ("tatoeba", tatoeba)]:
        tokens = {w for t in texts for w in t.split()}
        result[label + "_vocative_cells_with_token"] = sum(
            bool(({r["prediction"]} | set(r["reference"].split(" / "))) & tokens)
            for r in voc
        )
    return result


if __name__ == "__main__":
    db = payload("Lafz.html")
    results = {l: assess(l, db) for l in PAGES}
    print(results)
    (OUT / "conversation.json").write_text(json.dumps(results, indent=2))
