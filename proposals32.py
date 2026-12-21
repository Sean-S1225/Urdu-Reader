"""Create review drafts only. No network requests."""
from collections import Counter
import csv
from urllib.parse import quote
from evidence32 import OUT, BASE, rows, annotated
from quarantine32 import GENDER


def url(l, w):
    return (
        "https://en.wiktionary.org/wiki/"
        + quote(w.replace(" ", "_"))
        + ("#Hindi" if l == "hi" else "#Urdu")
    )


READINGS = {
    "ये": "Give full postpositional readings, including inse for इनसे and inko for इनको.",
    "सब": "Change the reading of सबका from sabko to sabkā. Retain sabko for सबको.",
    "तूने": "Check the genitive तेरा against terā, including the final long vowel.",
    "طے کرنا": "Derive the habitual from kar, e.g. tai kartā hū̃. Remove the extra nā in karnātā.",
    "بھجن": "Restore the stem in both plurals, e.g. bhajanõ and bhajano. Verify the base reading.",
    "کیا": "Check the plural column for copied forms of کون. کیا should read kyā where retained.",
}


def recommendation(w, c):
    if c == "Reading":
        return READINGS[w]
    if c == "Template":
        return (
            "Inspect parameter 2 and supply the missing romanized stem. Preview every tense."
            + (
                " Remove duplicated nā from the infinitive too."
                if w == "نبھانا"
                else ""
            )
        )
    if w == "अंतरा":
        return "Remove the visible internal asterisk in the alternative series while preserving the alternative reading."
    if w == "प्राण पखेरू उड़ जाना":
        return "Restore प्राण at the start of both spelling and reading throughout the compound conjugation."
    if w in ("विलायती पानी", "अपरिमेय संख्या", "क्ष-किरण", "सगर्भता"):
        return (
            "Restore the missing invariant prefix in every written form. Check that the direct singular is "
            + w
            + "."
        )
    if w == "لبھانا":
        return "Pass the stem لبھا instead of the full infinitive to the conjugation. Preview both scripts."
    if w == "لیکھنی":
        return "Replace the copied ندی series. Check لیکھنی, لیکھنیاں, لیکھنیوں and لیکھنیو against the existing readings."
    return (
        "Rebuild from the correct stem so the direct singular is "
        + w
        + ". Verify every suffixed spelling and reading before submission."
    )


def proposals():
    disagreements = rows(OUT / "evidence.tsv")
    records = rows("reviewed31.tsv")
    records.extend(
        dict(
            word=r["word"],
            lang="ur",
            category="Gender",
            observation=r["prediction"] + " → " + r["reference"][-1],
        )
        for r in rows(BASE / "ur-rules.tsv")
        if r["cell"] == "gender"
    )
    for l in ["hi", "ur"]:
        tagged = annotated(l)
        for record in records:
            if record["lang"] != l:
                continue
            w, c, obs = (record[k] for k in ("word", "category", "observation"))
            check = "rendered page reviewed in M31"
            support = ""
            ids = []
            result = ""
            if c == "Gender":
                assert w in GENDER
                if l == "ur":
                    check = "extract only · verify template"
                masc, fem = [
                    {i for s, f, i in tagged[w, "NOUN"] if f.get("Gender") == g}
                    for g in ("Masc", "Fem")
                ]
                ids = sorted(masc | fem)
                support = f"{len(masc)} masculine · {len(fem)} feminine"
                plural = next(
                    (
                        r
                        for r in disagreements
                        if r["lang"] == l
                        and r["word"] == w
                        and r["cell"] == "direct plural"
                    ),
                    None,
                )
                if masc and fem:
                    result = "Mixed"
                    action = "Separate senses and check agreement in each before changing gender."
                elif max(len(masc), len(fem)) < 2:
                    result = "Sparse"
                    action = "Compare head gender and declension class with a second source. Hold the change."
                else:
                    g = "m" if masc else "f"
                    label = "masculine" if masc else "feminine"
                    if g == obs[0]:
                        result = "Head supported"
                        action = (
                            "Check the "
                            + label
                            + " declension class and retain the head gender."
                        )
                    else:
                        result = "Table supported"
                        action = (
                            "Verify a "
                            + label
                            + " head label against the sense before changing the table."
                        )
                if plural and plural["choice"]:
                    action += (
                        " Attested plural candidate "
                        + (
                            plural["prediction"]
                            if plural["choice"] == "rule"
                            else plural["reference"]
                        )
                        + "."
                    )
            else:
                action = recommendation(w, c)
            yield dict(
                lang=l,
                word=w,
                category=c,
                source_check=check,
                issue=obs,
                gender_support=support,
                gender_result=result,
                proposal=action,
                source=url(l, w),
                sentence_ids=" ".join(ids),
            )


if __name__ == "__main__":
    data = list(proposals())
    assert len(data) == len(set((r["lang"], r["word"]) for r in data)) == 90
    print(Counter((r["lang"], r["gender_result"]) for r in data))
    with (OUT / "proposals.tsv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(data)
