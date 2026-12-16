import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.check_creative import inventory, render


class CreativeTools(unittest.TestCase):
    def test_only_real_styles(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("_template", "paper", "ink"):
                file = root / "styles" / name / "STYLE.md"
                file.parent.mkdir(parents=True)
                file.touch()
            info = inventory(root)
            self.assertEqual(info["styles"], ["ink", "paper"])
            self.assertEqual(info["style_count"], 2)
            self.assertFalse(info["renderer"])

    def test_missing_renderer(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaisesRegex(ValueError, "video.mjs"):
                render(root, inventory(root))
            self.assertEqual(list(root.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
