import unittest
from morphology26 import predict, partition, reference


class TestMorphology(unittest.TestCase):
    def test_declension(self):
        for lang, word, gender, plural, oblique in [
            ("ur", "کتاب", "f", "کتابیں", "کتابوں"),
            ("ur", "لڑکی", "f", "لڑکیاں", "لڑکیوں"),
            ("hi", "लड़की", "f", "लड़कियाँ", "लड़कियों"),
            ("hi", "लड़का", "m", "लड़के", "लड़कों"),
        ]:
            forms = predict(lang, word, "noun", gender)[1]
            self.assertEqual(forms["direct plural"], plural)
            self.assertEqual(forms["oblique plural"], oblique)

    def test_halant(self):
        forms = predict("hi", "विद्युत्", "noun", "f")[1]
        self.assertEqual(forms["direct plural"], "विद्युतें")
        self.assertEqual(forms["oblique singular"], "विद्युत्")
        self.assertEqual(forms["oblique plural"], "विद्युतों")
        forms = predict("hi", "भगवान्", "noun", "m")[1]
        self.assertEqual(forms["direct plural"], "भगवान्")
        self.assertEqual(forms["vocative plural"], "भगवानो")

    def test_withhold(self):
        self.assertFalse(predict("ur", "فہرست", "noun")[1])
        self.assertFalse(predict("hi", "सुंदर", "adj")[1])
        self.assertEqual(predict("hi", "खाना", "verb")[0], "habitual-only")

    def test_agreement(self):
        self.assertEqual(
            predict("hi", "नीला", "adj")[1]["oblique masculine singular"], "नीले"
        )
        self.assertEqual(
            predict("ur", "پڑھنا", "verb")[1]["habitual feminine plural"], "پڑھتیں"
        )
        self.assertEqual(
            predict("ur", "آنا", "verb")[1]["perfective feminine singular"], "آئی"
        )
        self.assertEqual(
            predict("hi", "जाना", "verb")[1]["perfective masculine plural"], "गए"
        )

    def test_light_verb(self):
        self.assertEqual(partition("ur", "کرنا"), partition("ur", "مدد کرنا"))
        self.assertEqual(
            predict("ur", "مدد کرنا", "verb")[1]["perfective feminine singular"],
            "مدد کی",
        )

    def test_reference(self):
        row = {
            "pos": "verb",
            "forms": [
                {
                    "source": "conjugation",
                    "form": "किया",
                    "tags": ["direct", "masculine", "singular", "perfective"],
                },
                {
                    "source": "conjugation",
                    "form": "किये",
                    "tags": ["oblique", "masculine", "singular", "perfective"],
                },
            ],
        }
        self.assertEqual(
            reference("hi", row)[frozenset(["masculine", "singular", "perfective"])],
            {"किया"},
        )
