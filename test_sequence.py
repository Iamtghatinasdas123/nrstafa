import tempfile
import unittest
from pathlib import Path
from demo import generate
from framemanifest import validate
from sequence import build


class TestSequence(unittest.TestCase):
    def test_missing_tail_and_middle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "frames"
            generate(root)
            (root / "ball-002.png").unlink()
            data = build(root, "ball-", 3, 1, 5, 24, True)
            self.assertEqual(validate(data, root), [
                "render[2] ball-002.png: missing file",
                "render[5] ball-005.png: missing file",
            ])

    def test_limits(self):
        with self.assertRaisesRegex(ValueError, "bounds"):
            build(Path("."), "", 6, 0, 100000, 24)

    def test_prefix(self):
        with self.assertRaisesRegex(ValueError, "prefix"):
            build(Path("."), "../", 4, 1, 5, 24)
