"""Compare identical Platts inputs against both frozen provisional readings."""
from pathlib import Path
import hashlib, json, re, unicodedata


def exact(t):
    return unicodedata.normalize("NFC", t.strip())


def folded(t):
    t = unicodedata.normalize("NFKC", t).translate(str.maketrans("يكه", "یکہ"))
    return re.sub(r"[\sـ\u064b-\u065f\u0670\u200c\u200d]", "", t)


def distance(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        curr = [i]
        for j, y in enumerate(b, 1):
            curr.append(min(curr[-1] + 1, d[j] + 1, d[j - 1] + (x != y)))
        d = curr
    return d[-1]


def main():
    base = Path("reports/m37")
    refs = {
        int(r["id"]): r["values"]
        for r in json.loads(Path("reports/p19/cross.json").read_text())
    }
    assert set(refs) == set(range(1, 38))
    for name, record in json.loads((base / "ocr.json").read_text()).items():
        assert (
            hashlib.sha256(
                (base / "models" / (name + ".traineddata")).read_bytes()
            ).hexdigest()
            == record["model"]
        )
        for style in ("plain", "thin"):
            rows = [r for r in record["items"] if r["style"] == style]
            assert [r["id"] for r in rows] == list(range(1, 38))
            for r in rows:
                assert (
                    r["sha"]
                    == hashlib.sha256(
                        Path(f'reports/p19/{r["id"]}-ur-{style}.png').read_bytes()
                    ).hexdigest()
                )
            for ref in "AB":
                pairs = [(exact(refs[r["id"]][ref][0]), exact(r["text"])) for r in rows]
                raw = sum(a == b and "�" not in b for a, b in pairs)
                key = sum(folded(a) == folded(b) and "�" not in b for a, b in pairs)
                cer = sum(distance(a, b) for a, b in pairs) / sum(
                    len(a) for a, b in pairs
                )
                print(
                    name,
                    style,
                    ref,
                    raw,
                    key,
                    round(cer * 100, 1),
                    sum(not b for a, b in pairs),
                )


if __name__ == "__main__":
    main()
