import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from PIL import Image
from demo import generate
from framemanifest import main, validate


class TestHandoff(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "scene"
        self.data = generate(self.root)
        self.asset = self.data["assets"]["ball"]
        self.second = self.data["shots"][1]
        self.png = self.root / self.asset["files"][0]

    def check(self, phrase):
        self.assertIn(phrase, str(validate(self.data, self.root)))

    def test_valid(self):
        self.assertEqual(validate(self.data, self.root), [])

    def test_missing_frame(self):
        self.png.unlink()
        self.check("ball[1] ball-001.png: missing")

    def test_corrupt(self):
        self.png.write_bytes(b"bad")
        self.check("invalid PNG")

    def test_opaque(self):
        Image.new("RGBA", (128, 128), "red").save(self.png)
        self.check("no transparent")

    def test_empty(self):
        Image.new("RGBA", (128, 128)).save(self.png)
        self.check("invisible")

    def test_background(self):
        self.asset["cutout"] = False
        Image.new("RGB", (128, 128)).save(self.png)
        self.assertFalse(validate(self.data, self.root))

    def test_wrong_size(self):
        self.asset["size"] = [100, 100]
        self.check("got [128, 128]")

    def test_traversal(self):
        self.asset["files"] = ["../outside.png"]
        self.check("relative path")

    def test_absolute(self):
        self.asset["files"] = ["C:/outside.png"]
        self.check("relative path")

    def test_gap(self):
        self.second["start"] = 26
        self.check("gap")

    def test_overlap(self):
        self.second["start"] = 24
        self.check("overlap")

    def test_reversed(self):
        self.second["end"] = 22
        self.check("invalid frame range")

    def test_duplicate(self):
        self.second["id"] = "roll"
        self.check("duplicate id")

    def test_reference(self):
        self.second["assets"] = ["ghost"]
        self.check("unknown asset ghost")

    def test_duration(self):
        self.data["frames"] = 49
        self.check("ends at 48")

    def test_bool(self):
        self.data["fps"] = True
        self.check("positive integer")

    def test_bad_input(self):
        self.assertTrue(validate([], self.root))

    def test_cli(self):
        path = self.root / "scene.json"
        for status in [0, 1, 2]:
            if status == 1:
                self.png.unlink()
            if status == 2:
                path.write_text('{"x":1,"x":2}')
            with redirect_stdout(io.StringIO()) as result:
                self.assertEqual(main([str(path), "--json"]), status)
            report = json.loads(result.getvalue())
            self.assertEqual(report["ok"], status == 0)
            if status == 2:
                self.assertIn("duplicate key", str(report))

    def test_animated_png_is_rejected(self):
        first = Image.new("RGBA", (128, 128))
        first.paste((255, 0, 0, 255), (0, 0, 64, 128))
        second = Image.new("RGBA", (128, 128))
        second.paste((0, 0, 255, 255), (64, 0, 128, 128))
        first.save(
            self.png, save_all=True, append_images=[second], duration=100, loop=0
        )
        self.check("expected a single PNG up to 40 megapixels")
        first.save(self.png)
        self.assertEqual(validate(self.data, self.root), [])
