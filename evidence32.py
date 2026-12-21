"""Evidence by disputed grammatical slot. Do not infer correctness from frequency alone."""
from collections import defaultdict, Counter
from pathlib import Path
from contexts32 import BASE, OUT, rows, norm
from frequency import NEWS
import json, csv, hashlib


def annotated(l):
    tagged = defaultdict(list)
    paths = [
        Path(NEWS[l][0]),
        Path("raw/hi-dev.conllu")
        if l == "hi"
        else Path("../UD_Urdu-UDTB/ur_udtb-ud-dev.conllu"),
    ]
    seen = set()
    for path in paths:
        pin = (
            NEWS[l][1]
            if path == paths[0]
            else {
                "hi": "639f0ace31dbbea778e068cb89c0beaa37d1bfc4ae645dd2cb701747253ab951",
                "ur": "3f33498923f2e0aab4efc78ba5eb66e4288ab65ffbd9e5c0de9f32a084a81280",
            }[l]
        )
        if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(path)
        sid = None
        duplicate = False
        for line in path.open():
            if line.startswith("# sent_id = "):
                sid = line.strip().split(" = ")[1]
            if line.startswith("# text = "):
                duplicate = line in seen
                seen.add(line)
                continue
            f = line.strip().split("\t")
            if (
                duplicate
                or len(f) != 10
                or not f[0].isdigit()
                or f[3] not in ("NOUN", "ADJ")
            ):
                continue
            feats = dict(item.split("=", 1) for item in f[5].split("|") if "=" in item)
            tagged[norm(l, f[2]), f[3]].append((norm(l, f[1]), feats, sid))
    return tagged


def match(cell, feats):
    return all(
        feats.get(k) == v
        for key, k, v in (
            ("direct", "Case", "Nom"),
            ("oblique", "Case", "Acc"),
            ("vocative", "Case", "Voc"),
            ("plural", "Number", "Plur"),
            ("singular", "Number", "Sing"),
            ("masculine", "Gender", "Masc"),
            ("feminine", "Gender", "Fem"),
        )
        if key in cell.split()
    )


# Freeze the actual article IDs reviewed, independent of sample ordering.
WIKI = {
    (r["lang"], r["word"], r["cell"]): (r["choice"], r["pages"].split())
    for r in rows(Path(__file__).with_name("contexts32.tsv"))
}


def samples(l):
    s = defaultdict(list)
    with (OUT / (l + "-contexts.tsv")).open() as f:
        for w, cue, doc, _ in csv.reader(f, delimiter="\t"):
            s[w, cue].append(doc)
    return s


def signal(a, b, minimum, ratio=1):
    if a >= minimum and a > b * ratio:
        return "rule"
    if b >= minimum and b > a * ratio:
        return "table"
    return ""


def assess(l, r, tagged, wiki, examples):
    w, cell, p, ref = [r[k] for k in ("word", "cell", "prediction", "reference")]
    refs = set(ref.split(" / "))
    pos = "ADJ" if r["family"] == "adj-aa" else "NOUN"
    hits = defaultdict(set)
    gender = defaultdict(set)
    for surface, feats, sid in tagged[w, pos]:
        if feats.get("Gender"):
            gender[feats["Gender"]].add(sid)
        if match(cell, feats):
            hits[surface].add(sid)
    rule = hits[p]
    table = set().union(*(hits[v] for v in refs))
    other = {v: len(s) for v, s in hits.items() if s and v not in refs | {p}}
    which = ("rule" if rule else "table") if bool(rule) != bool(table) else ""
    cue = {
        "direct plural": "plural",
        "oblique singular": "post",
        "oblique plural": "post",
        "vocative plural": "address",
    }.get(cell, "")

    def n(v, key):
        return wiki.get(v, {}).get(key, 0)

    a = n(p, cue)
    b = max(n(v, cue) for v in refs)
    docs = n(p, "docs")
    rd = max(n(v, "docs") for v in refs)
    lead = signal(a, b, 5, 5)
    status = "open"
    choice = ""
    if " " in w:
        status = "compound"
    elif ref == "-":
        status = "missing"
    elif ref.startswith(p + " ("):
        status = "extraction"
    elif rule and table:
        status = "both tagged"
    elif which:
        choice = which
        status = "repeated tagged" if len(rule | table) >= 2 else "single tagged"
        if lead and which != lead:
            status = "mixed"
            choice = ""
    elif other:
        status = "other tagged"
    elif w in (
        "موتر",
        "لیکھنی",
        "پتا",
        "عرض",
        "کھان",
        "بین",
        "کرن",
        "ہوتا",
        "होता",
        "सविता",
        "जोधा",
        "पिया",
        "हरिमा",
        "चेकिया",
        "नोटा",
        "याता",
        "ثمن",
    ):
        status = "sense review"
    elif lead:
        choice = lead
        status = "context lead"
    elif a and b:
        status = "mixed"
    elif a or b:
        status = "weak context"
    key = (l, w, cell)
    pages = []
    if key in WIKI:
        choice, pages = WIKI[key]
        if choice == "both":
            assert all(set(examples[v, cue]).intersection(pages) for v in (p, ref))
            choice = ""
            status = "variants"
        else:
            assert not which and choice in ("rule", "table")
            assert len(set(pages)) >= 2 and set(pages) <= set(
                examples[p if choice == "rule" else ref, cue]
            )
            status = "reviewed context"
    elif key == ("ur", "ضلع", "direct plural"):
        # UDTB train-s525 uses the word within a title. Other plurals are attested.
        status = "other tagged"
        choice = ""
    elif key == ("hi", "पापा", "oblique plural") or status == "context lead":
        status = "sense review"
        choice = ""
    return dict(
        lang=l,
        line=r["line"],
        word=w,
        cell=cell,
        prediction=p,
        reference=ref,
        status=status,
        choice=choice,
        rule_ud=len(rule),
        table_ud=len(table),
        others=json.dumps(other, ensure_ascii=False),
        ids=" ".join(sorted(rule | table)),
        masc=len(gender["Masc"]),
        fem=len(gender["Fem"]),
        cue=cue,
        rule_context=a,
        table_context=b,
        rule_articles=docs,
        table_articles=rd,
        pages=" ".join(pages),
    )


def main():
    data = []
    for l in ["hi", "ur"]:
        tagged = annotated(l)
        examples = samples(l)
        wiki = json.loads((OUT / (l + "-counts.json")).read_text())
        for r in rows(BASE / (l + "-rules.tsv")):
            if r["cell"] != "gender":
                data.append(assess(l, r, tagged, wiki, examples))
    assert len(data) == 522 and len([r for r in data if r["pages"]]) == len(WIKI)
    with (OUT / "evidence.tsv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(data)
    print(Counter((r["status"], r["choice"]) for r in data))


if __name__ == "__main__":
    main()
