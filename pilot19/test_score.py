import unittest
from score import page, editops, key, strict


def sample(pos):
    return [pos, "H", "مثال", "", "ā", ", test.", ""]


class Evaluation(unittest.TestCase):
    def test_global(self):
        self.assertEqual(editops("abc", "xxabczz"), {"ins": 4, "sub": 0})
        self.assertEqual(sum(editops("kitten", "sitting").values()), 3)
        self.assertEqual(editops("abc", "")["del"], 3)

    def test_start(self):
        a = [sample(10), sample(106)]
        counts = page(a, [sample(42), sample(160)])
        self.assertEqual(
            [counts[x] for x in ("start", "miss", "extra", "whole", "hi_n")],
            [1, 1, 1, 1, 0],
        )
        self.assertEqual(counts["edits"], 2 * len(a[0][5]))

    def test_abstain(self):
        a = sample(0)
        a[2] = "�"
        self.assertEqual(page([a], [a])["whole"], 0)

    def test_absent(self):
        a = sample(5)
        a[3] = "ह"
        scores = page([sample(5)], [a])
        self.assertEqual(scores["hi_absent_fp"], 1)
        self.assertEqual(scores["whole"], 0)

    def test_unicode(self):
        self.assertNotEqual(strict("ك"), strict("ک"))
        self.assertEqual(key("ك", "ur"), key("ک", "ur"))
        self.assertNotEqual(key("ھ", "ur"), key("ہ", "ur"))
        self.assertEqual(key("क़", "hi"), key("क", "hi"))
        self.assertNotEqual(strict("a"), strict("ā"))
        self.assertEqual(strict("ā"), strict("a\u0304"))

    def test_no_free_context(self):
        a = sample(12)
        a[5] += " more"
        self.assertEqual(page([sample(12)], [a])["ins"], 5)
        self.assertEqual(page([sample(12)], [a])["whole"], 0)


if __name__ == "__main__":
    unittest.main()
