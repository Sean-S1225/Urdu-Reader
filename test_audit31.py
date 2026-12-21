import unittest
from audit31 import compatible, gender_conflict, issues, separate_readings


class AuditTests(unittest.TestCase):
    def test_readings(self):
        for l, w, r in [
            ("ur", "لیکھنی", "lekhanī"),
            ("ur", "کتاب", "kitāb"),
            ("hi", "गेंद", "gẽd"),
            ("hi", "पानी", "pānī"),
        ]:
            self.assertTrue(compatible(l, w, r), w)
        for l, w, r in [
            ("ur", "ندی", "lekhanī"),
            ("ur", "کیا", "kaun"),
            ("hi", "पानी", "vilāyatī pānī"),
        ]:
            self.assertFalse(compatible(l, w, r), w)

    def test_vowels(self):
        self.assertIn(
            "vowel", set(issues("hi", "सब", "सबका", "sabko", {"genitive"}, "pron"))
        )
        self.assertNotIn(
            "vowel", set(issues("hi", "सब", "सबका", "sabkā", {"genitive"}, "pron"))
        )

    def test_template(self):
        self.assertEqual(
            set(
                issues(
                    "ur", "چلانا", "چلاتا ہوں", "{{{2}}}tā hū̃", {"habitual"}, "verb"
                )
            ),
            {"template"},
        )

    def test_alternatives(self):
        fs = [
            dict(form=v, source="conjugation", tags=["perfective"])
            for v in ("गई", "जायी", "gaī", "jāyī")
        ]
        self.assertEqual(separate_readings(fs), {0: "gaī", 1: "jāyī"})
        self.assertFalse(separate_readings(fs[:3]))
        fs[1]["tags"] = ["plural"]
        self.assertFalse(separate_readings(fs))

    def test_gender(self):
        r = dict(
            head_templates=[dict(name="ur-noun", args={"1": "f"})],
            forms=[dict(form="ur-noun-c-m", tags=["inflection-template"])],
        )
        self.assertEqual(gender_conflict(r), ("f", ["ur-noun-c-m"]))
        r["forms"][0]["form"] = "ur-noun-c-f"
        self.assertIsNone(gender_conflict(r))

    def test_anchor(self):
        self.assertIn(
            "head",
            set(
                issues(
                    "ur",
                    "نبھانا",
                    "نبھانانا",
                    "nibhānānā",
                    {"direct", "infinitive"},
                    "verb",
                )
            ),
        )
        self.assertNotIn(
            "head",
            set(issues("hi", "लड़का", "लड़के", "laṛke", {"direct", "plural"}, "noun")),
        )
