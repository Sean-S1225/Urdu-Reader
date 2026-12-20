import unittest
import numpy as np
from PIL import Image, ImageDraw
from spot import rank


class Retrieval(unittest.TestCase):
    def test_translation_and_exclusion(self):
        images = []
        for x, y in [(8, 10), (12, 9), (18, 14)]:
            im = Image.new("L", (100, 70), 255)
            d = ImageDraw.Draw(im)
            d.rectangle((x, y, x + 8, y + 40), fill=0)
            if x == 18:
                d.rectangle((x, y + 30, x + 55, y + 40), fill=0)
            images.append(im)
        images.append(Image.new("L", (100, 70), 255))
        s = rank(images, 1.25)
        self.assertTrue(np.isfinite(s).all())
        self.assertTrue((s.diagonal() == -1).all())
        self.assertEqual(s.argmax(axis=1)[:2].tolist(), [1, 0])
        self.assertAlmostEqual(s[0, 1], 1, places=5)
        self.assertEqual(s[0, 3], 0)


if __name__ == "__main__":
    unittest.main()
