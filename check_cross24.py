"""Small deterministic checks for the M24 script pilot."""
import unittest

from cross24 import Draft


class CheckCross(unittest.TestCase):
    def setUp(self):
        self.engine = Draft({"hi": {}, "ur": {}}, {"hi": {}, "ur": {}})
        for u, h, r in [
            ("فہرست", "फ़ेहरिस्त", "fihrist"),
            ("پل", "पल", "pal"),
            ("پل", "पुल", "pul"),
            ("میں", "मैं", "ma͠i"),
            ("میں", "में", "mẽ"),
            ("آم", "आम", "ām"),
            ("عام", "आम", "ām"),
            ("کل", "कल", "kal"),
            ("کل", "कुल", "kul"),
        ]:
            for l, w, t, v in [("ur", u, "hi", h), ("hi", h, "ur", u)]:
                self.engine.links[l, w].add(v)
                self.engine.readings[t, r].add(v)

    def draft(self, l, text, roman=""):
        return self.engine.convert(l, {"text": text, "roman": roman})["draft"]

    def test_collisions(self):
        for w in ["پل", "میں", "کل"]:
            self.assertIsNone(self.draft("ur", w))
        self.assertIsNone(self.draft("hi", "आम", "ām"))
        self.assertEqual(self.draft("ur", "پل میں", "pul mẽ"), "पुल में")
        self.assertEqual(self.draft("ur", "پل، پل؟", "pal, pul?"), "पल, पुल?")
        self.assertEqual(self.draft("ur", "کل", "kul"), "कुल")

    def test_abstain(self):
        self.assertIsNone(self.draft("ur", "پل میں", "pul"))
        self.assertIsNone(self.draft("ur", "فہرست unknown"))
        self.assertIsNone(self.draft("ur", "فہرست فہرست پل"))
        self.assertIsNone(self.draft("ur", "123"))

    def test_punctuation(self):
        self.assertEqual(self.draft("hi", "फ़ेहरिस्त।"), "فہرست۔")
        self.assertEqual(self.draft("ur", "فِہرست۔"), "फ़ेहरिस्त।")


if __name__ == "__main__":
    unittest.main()
