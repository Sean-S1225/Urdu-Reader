import re, json, glob
from pathlib import Path

cases = []


def add(sentence, start, surface, lemma, pos, feature, meaning, source):
    assert sentence[start : start + len(surface)] == surface
    cases.append(
        dict(
            sentence=sentence,
            start=start,
            end=start + len(surface),
            surface=surface,
            lemma=lemma,
            pos=pos,
            features=feature,
            meaning=meaning,
            source=source,
            alternatives=[],
            review="context checked by assistant, speaker review pending",
            register="news" if source.startswith("UD") else "constructed",
            split="held-out" if source.startswith("UD") else "development",
        )
    )


for line in open("targets.txt"):
    text, *fields = line.strip().split("|")
    m = re.search(r"\[(.+?)\]", text)
    add(
        text.replace("[", "").replace("]", ""),
        m.start(),
        m[1],
        *fields,
        "original fixtures"
    )
blocks = Path(glob.glob("../UD_Urdu-UDTB/*test.conllu")[0]).read_text().split("\n\n")
for line in open("news.txt"):
    n, s, l, p, g = line.split()
    block = blocks[int(n) - 1].splitlines()
    sentence = block[1].removeprefix("# text = ")
    token = next(t.split("\t") for t in block if "\t" in t and t.split("\t")[1] == s)
    start = re.search(r"(?<!\S)" + s + r"(?=\s|۔|$)", sentence).start()
    add(
        sentence,
        start,
        s,
        l,
        p,
        token[5],
        g,
        "UD Urdu-UDTB test-s" + n + " #" + token[0],
    )
Path("reports").mkdir(exist_ok=True)
Path("reports/cases.json").write_text(json.dumps(cases, ensure_ascii=False, indent=2))
print(len(cases))
