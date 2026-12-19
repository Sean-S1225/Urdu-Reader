"""Regression tests against the pinned Kaikki source tables."""
import json, unittest
from paradigms import grid
from build import source


class Paradigms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = {}
        for l in ("ur", "hi"):
            with source(
                "kaikki" if l == "ur" else "hindi", l + ".jsonl"
            ).open() as source_file:
                for r in map(json.loads, source_file):
                    if r["word"] in ("پڑھنا", "کتاب", "کرنا", "किताब", "पढ़ना", "करना"):
                        cls.raw[r["word"]] = r

    def test_nouns(self):
        for l, w, direct, oblique in [
            ("ur", "کتاب", "کتابیں", "کتابوں"),
            ("hi", "किताब", "किताबें", "किताबों"),
        ]:
            r = self.raw[w]
            rows = grid(l, r)[0][3]
            self.assertEqual(rows[:2], [["Direct", w, direct], ["Oblique", w, oblique]])
            bad = {"form": w, "tags": ["direct", "plural"], "source": "declension"}
            self.assertFalse(grid(l, dict(r, forms=[*r["forms"], bad])))
            self.assertFalse(
                grid(
                    l,
                    dict(
                        r,
                        forms=[
                            f for f in r["forms"] if "vocative" not in f.get("tags", [])
                        ],
                    ),
                )
            )

    def test_verbs(self):
        for l, w, a, b in [
            ("ur", "پڑھنا", "پڑھتا ہوں", "پڑھتی ہوں"),
            ("hi", "पढ़ना", "पढ़ता हूँ", "पढ़ती हूँ"),
        ]:
            r = self.raw[w]
            self.assertEqual(grid(l, r)[0][3][0][1:], [a, b])
            bad = [
                dict(f, tags=["error-unrecognized-form", *f["tags"]])
                if "present" in f.get("tags", [])
                else f
                for f in r["forms"]
            ]
            self.assertFalse(
                any(g[0] == "Present habitual" for g in grid(l, dict(r, forms=bad)))
            )
        self.assertEqual(len(grid("ur", self.raw["کرنا"])[0][3]), 2)
        self.assertEqual(len(grid("hi", self.raw["करना"])[0][3]), 4)


if __name__ == "__main__":
    unittest.main()
