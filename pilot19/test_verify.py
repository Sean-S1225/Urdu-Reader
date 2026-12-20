import unittest
from verify import check, urdu, roman, devanagari


class Screen(unittest.TestCase):
    def test_marks(self):
        self.assertEqual(roman("k͟h"), urdu("خ"))
        self.assertNotEqual(roman("kh"), urdu("خ"))
        self.assertNotEqual(roman("t"), roman("ṭ"))
        self.assertNotEqual(roman("b"), roman("bh"))
        self.assertEqual(devanagari("ड़"), roman("ṛ"))
        self.assertEqual(devanagari("झ"), roman("jh"))

    def test_weak(self):
        self.assertEqual(check("بم", "bam")["status"], "compatible")
        self.assertEqual(check("بم", "pam")["status"], "conflict")
        self.assertEqual(check("بم", "bam", "पम")["status"], "conflict")
        self.assertEqual(check("بم", "�am")["status"], "unknown")
        self.assertEqual(check("بم")["status"], "unknown")

    def test_limits(self):
        self.assertEqual(urdu("ٹ"), roman("ṭ"))
        self.assertEqual(urdu("ڑ"), urdu("ڙ"))
        self.assertEqual(urdu("س"), urdu("ص"))
        self.assertEqual(urdu("ا"), roman("ā"))
        self.assertNotEqual(urdu("ن"), urdu("م"))


if __name__ == "__main__":
    unittest.main()
