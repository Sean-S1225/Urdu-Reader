import unittest
from morphology33 import predict, alternatives, baseline
from testset33 import bundle


class Rules(unittest.TestCase):
    def test_retention(self):
        for word in ("नाना", "पिता", "राजा", "आयातकर्ता", "जन्मदाता"):
            forms = predict("hi", word, "noun", "m")[1]
            self.assertEqual(forms["direct plural"], word)
            self.assertEqual(forms["oblique plural"], word + "ओं")
        self.assertEqual(predict("hi", "जूता", "noun", "m")[1]["direct plural"], "जूते")
        self.assertFalse(predict("hi", "पिता", "noun")[1])

    def test_new_families(self):
        for lang, word, gender, plural, oblique in [
            ("hi", "आदमी", "m", "आदमी", "आदमियों"),
            ("hi", "गुरु", "m", "गुरु", "गुरुओं"),
            ("hi", "भाषा", "f", "भाषाएँ", "भाषाओं"),
            ("ur", "آدمی", "m", "آدمی", "آدمیوں"),
            ("ur", "دعا", "f", "دعائیں", "دعاؤں"),
        ]:
            forms = predict(lang, word, "noun", gender)[1]
            self.assertEqual(forms["direct plural"], plural)
            self.assertEqual(forms["oblique plural"], oblique)
        self.assertFalse(predict("hi", "चिड़िया", "noun", "f")[1])

    def test_variants(self):
        variants = alternatives("hi", "चाचा", "noun", "m")
        self.assertNotIn("vocative plural", variants)
        self.assertEqual(variants["direct plural"], {"चाचे"})
        self.assertEqual(
            alternatives("ur", "ضلع", "noun", "m"), {"oblique singular": {"ضلعے"}}
        )
        self.assertFalse(alternatives("ur", "ضلع", "adj", "m"))

    def test_adjective(self):
        forms = predict("ur", "نیا", "adj")[1]
        self.assertEqual(forms["direct masculine plural"], "نئے")
        self.assertEqual(forms["direct feminine singular"], "نئی")

    def test_perfectives(self):
        cell = "perfective feminine singular"
        self.assertEqual(predict("ur", "کھانا", "verb")[1][cell], "کھائی")
        self.assertEqual(predict("hi", "खाना", "verb")[1][cell], "खायी")
        self.assertEqual(alternatives("hi", "खाना", "verb")[cell], {"खाई"})
        for lang, word in [("hi", "चले जाना"), ("ur", "آنا"), ("hi", "लेना")]:
            self.assertEqual(predict(lang, word, "verb"), baseline(lang, word, "verb"))
            self.assertFalse(alternatives(lang, word, "verb"))

    def test_news_criteria(self):
        feats = dict(Gender="Fem", Number="Sing", Aspect="Perf")
        self.assertIsNone(bundle("verb", feats))
        self.assertEqual(
            bundle("verb", dict(feats, VerbForm="Part")), "perfective feminine singular"
        )
