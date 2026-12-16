import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import retention


class Retention(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.p = Path(d.name) / "input.csv"
        self.sample = (
            Path(retention.__file__).with_suffix(".csv").read_text(encoding="utf8")
        )

    def run_case(self, text):
        self.p.write_text(text, encoding="utf8")
        return retention.analisar(self.p)

    def test_example(self):
        self.assertIn("8.00 pontos", self.run_case(self.sample))

    def test_window(self):
        self.assertNotIn(
            "Amplitude", self.run_case(self.sample.replace("24;3", "48;3", 1))
        )

    def test_invalid(self):
        for a, b in [
            ("post-02", "post-01"),
            (";72;", ";101;"),
            (";72;", ";nan;"),
            ("24;3", "24;31"),
        ]:
            with self.subTest(b=b), self.assertRaises(ValueError):
                self.run_case(self.sample.replace(a, b))
