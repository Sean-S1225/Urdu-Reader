"""Review-only exceptions with explicit source conflict. Never feed web tables."""
from morphology33 import predict as original
from pathlib import Path
import json, csv
from collections import Counter


def predict(lang, word, pos, gender=None):
    family, forms = original(lang, word, pos, gender)
    if pos != "noun" or gender != "m":
        return family, forms
    if lang == "ur" and word == "سزا":
        _, female = original(lang, word, pos, "f")
        return (
            "gender-conflict-review",
            {k: v for k, v in female.items() if k != "vocative plural"},
        )
    if lang == "hi" and word == "कालाधन":
        return "internal-agreement-review", {"oblique singular": "कालेधन"}
    return family, forms


def review():
    records = json.loads(Path("reports/m38/review.json").read_text())["forms"]
    counts = Counter()
    groups = {}
    for i, r in records.items():
        c = r["case"]
        key = (c["lang"], c["lemma"], c["pos"], c["gender"])
        group = groups.setdefault(key, [])
        old = original(*key)[1].get(c["cell"])
        family, forms = predict(*key)
        new = forms.get(c["cell"])
        assert old in (c["A"], c["B"])
        status = "hold" if old == new else ("abstain" if new is None else "candidate")
        if status == "candidate":
            assert new in (c["A"], c["B"])
        counts[(status, r["choice"])] += 1
        group.append(
            dict(
                id=i,
                slot=c["cell"],
                before=old,
                after=new,
                status=status,
                evidence=r["support"],
                choice=r["choice"],
                reason=r["decision"]["reason"],
            )
        )
    assert len(records) == 271
    print(len(groups), counts)
    Path("reports/m39/morphology.json").write_text(
        json.dumps(
            [dict(key=k, cells=v) for k, v in groups.items()],
            ensure_ascii=False,
            indent=1,
        )
    )


if __name__ == "__main__":
    review()
