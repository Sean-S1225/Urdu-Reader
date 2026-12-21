import json
import unittest
from audio28 import ROOT, clean, inventory


class AudioInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "pilot.jsonl").open() as stream:
            cls.rows = list(map(json.loads, stream))

    def test_boundary(self):
        with self.assertRaises(ValueError):
            inventory({"profile": "local"})
        self.assertEqual(clean("  फ़  "), clean("फ़"))

    def words(self, locale, spelling):
        return [r for r in self.rows if r["locale"] == locale and r["text"] == spelling]

    def test_readings(self):
        bridge = self.words("ur-PK", "پل")
        self.assertEqual({r["reading"] for r in bridge}, {"pal", "pul"})
        self.assertEqual(len({r["id"] for r in bridge}), 2)
        self.assertEqual(len(self.words("en-US", "read")), 2)
        self.assertEqual(self.words("en-GB", "read")[0]["evidence"], "unresolved")

    def test_sample(self):
        self.assertEqual(len(self.rows), 1000)
        self.assertEqual(len({r["id"] for r in self.rows}), 1000)
        for row in self.rows:
            self.assertTrue(row["spelling_sources"])
            self.assertEqual(row["status"], "pending review")

        def examples(locale):
            return {r["text"] for r in self.rows
                    if r["kind"] == "sentence" and r["locale"] == locale}

        self.assertEqual(examples("en-US"), examples("en-GB"))


if __name__ == "__main__":
    unittest.main()
