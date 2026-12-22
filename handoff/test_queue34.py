from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile, unittest
from handoff.queue34 import process


class QueueTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "reports").mkdir()
        (self.root / "assignments").mkdir()
        (self.root / "tasks.json").write_text("{}")
        for name in ("first", "second"):
            (self.root / "assignments" / (name + ".md")).write_text(name)
        self.call("add", "first")
        self.call("add", "second", "first")

    def call(self, action, *args):
        return process(self.root, action, list(args))

    def claim(self):
        return self.call("claim").splitlines()[0]

    def report(self, run):
        (self.root / "reports" / run / "REPORT.md").write_text("example")

    def test_race(self):
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda _: self.claim(), range(4)))
        self.assertEqual(results.count("BUSY"), 3)

    def test_gate(self):
        run = self.claim()
        with self.assertRaises(ValueError):
            self.call("submit", run)
        self.report(run)
        self.call("submit", run)
        self.assertEqual(self.claim(), "EMPTY")
        self.call("accept", run, "checked")
        self.assertTrue(self.claim().startswith("second-"))

    def test_recovery(self):
        run = self.claim()
        self.report(run)
        self.call("block", run)
        self.assertEqual(self.claim(), "EMPTY")
        self.call("retry", run, "fixed")
        new = self.claim()
        self.assertNotEqual(run, new)
        with self.assertRaises(ValueError):
            self.call("submit", run)
        self.call("retry", new, "stopped")
        self.assertTrue(self.claim().startswith("first-"))

    def test_bad_dependency(self):
        with self.assertRaises(ValueError):
            self.call("add", "first")
        (self.root / "assignments/third.md").touch()
        with self.assertRaises(ValueError):
            self.call("add", "third", "missing")
