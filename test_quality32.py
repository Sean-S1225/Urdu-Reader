import unittest
from pathlib import Path
from quarantine32 import keep, screen
from evidence32 import match, OUT, rows
from audit import rows as archive_rows


class Review(unittest.TestCase):
    def test_senses_and_homographs(self):
        e = dict(
            k="Hindi",
            l="hi",
            p="noun",
            w="स्थान",
            grid=[1],
            s=["place"],
            f=[["स्थानें", "direct plural"], ["स्थानों", "oblique plural"]],
        )
        self.assertEqual(screen([e]), dict(hidden=1, links=1))
        self.assertNotIn("grid", e)
        self.assertEqual(e["s"], ["place"])
        self.assertEqual(e["f"], [["स्थानों", "oblique plural"]])
        self.assertEqual(screen([e]), dict(hidden=0, links=0))
        self.assertTrue(keep("ur", "دعا", "دعائیں", "direct plural"))
        self.assertFalse(keep("ur", "دغا", "دُعائیں", "direct plural"))
        self.assertFalse(keep("ur", "نبھانا", "نِبھاناتا", "habitual"))
        self.assertTrue(keep("ur", "نبھانا", "نبھاتا", "habitual"))

    def test_grammatical_slot(self):
        self.assertTrue(match("oblique singular", dict(Case="Acc", Number="Sing")))
        self.assertFalse(match("oblique plural", dict(Case="Acc", Number="Sing")))
        self.assertFalse(
            match("direct masculine plural", dict(Case="Nom", Number="Plur"))
        )

    def test_corpus(self):
        data = rows(OUT / "evidence.tsv")
        self.assertEqual(len({(r["lang"], r["line"], r["cell"]) for r in data}), 522)
        for r in data:
            if r["status"] == "repeated tagged":
                self.assertGreaterEqual(len(set(r["ids"].split())), 2)
            if r["status"] == "reviewed context":
                self.assertGreaterEqual(len(set(r["pages"].split())), 2)
            if r["word"] == "पापा" and r["cell"] == "oblique plural":
                self.assertFalse(r["choice"])
        self.assertEqual(len(rows(OUT / "proposals.tsv")), 90)

    def test_unchanged_headwords(self):
        for lang, name, old in [("hi", "Hindi", 2), ("ur", "Urdu", 7)]:

            def archive(version):
                return archive_rows(Path(f"artifacts/{name}-Reader-{version}.zip"))

            def heads(version):
                return [r for r in archive(version) if r[2] != "non-lemma"]

            self.assertTrue(heads(old) == heads(old + 1))
            for r in archive(old + 1):
                if r[2] != "non-lemma":
                    continue
                for w, labels in r[5]:
                    for label in labels:
                        for t in label.split(" / "):
                            self.assertTrue(keep(lang, w, r[0], t))
