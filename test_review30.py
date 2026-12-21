import unittest
from review30 import screen


class ReviewTest(unittest.TestCase):
    def test_association_only(self):
        entry = dict(
            k="Reader", w="لیکھنی", f=[["ندِیاں", "plural"], ["لیکھنی", "singular"]]
        )
        river = dict(k="Reader", w="ندی", f=[["ندیاں", "plural"]])
        compound = dict(
            k="Hindi",
            w="प्राण पखेरू उड़ जाना",
            f=[["राण पखेरू उड़ गए", "past"], ["प्राण पखेरू उड़ गए", "past"]],
        )
        self.assertEqual(screen([entry, river, compound]), 2)
        self.assertEqual(entry["f"], [["لیکھنی", "singular"]])
        self.assertEqual(river["f"], [["ندیاں", "plural"]])
        self.assertEqual(compound["f"], [["प्राण पखेरू उड़ गए", "past"]])
        self.assertEqual(screen([entry, river, compound]), 0)
