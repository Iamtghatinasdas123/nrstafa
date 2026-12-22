import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from PIL import Image
from demo import generate
from framemanifest import main, validate
from framemanifest_reports import read_shots
from framemanifest_sequence import main as sequence


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "demo"
        self.data = generate(self.root)
        self.scene = self.root / "scene.json"
        self.csv = self.root / "shots.csv"
        self.html = self.root / "report.html"
        self.args = [str(self.root), "ball-", "1", "4", "--digits", "3"]

    def check(self, *extra):
        with redirect_stdout(io.StringIO()) as out:
            status = main([str(self.scene), "--json", *map(str, extra)])
        return status, json.loads(out.getvalue())

    def test_csv_override(self):
        before = self.scene.read_bytes()
        self.csv.write_text("id,start,end,assets\nangle,1,47,ball\n")
        code, result = self.check("--shots-csv", self.csv)
        self.assertEqual(code, 1)
        self.assertIn("ends at 47", result["errors"][0])
        self.assertEqual(self.scene.read_bytes(), before)

    def test_csv_quoting(self):
        self.csv.write_text('id,start,end,assets\n"wide, left",1,48,sky | ball\n',
                            encoding="utf-8-sig")
        shot = read_shots(self.csv)[0]
        self.assertEqual(shot["id"], "wide, left")
        self.assertEqual(shot["assets"], ["sky", "ball"])

    def test_csv_errors(self):
        for row in ["broken", "a,1,2,ball,x", "a,1.5,2,ball", '"unfinished']:
            with self.subTest(row=row):
                self.csv.write_text("id,start,end,assets\n" + row)
                self.assertEqual(self.check("--shots-csv", self.csv)[0], 2)

    def test_header(self):
        self.csv.write_text("wrong,columns\n")
        self.assertEqual(self.check("--shots-csv", self.csv)[0], 2)

    def test_html_duration(self):
        self.assertEqual(self.check("--html", self.html)[0], 0)
        self.assertIn("2.000 seconds", self.html.read_text())

    def test_html_escape(self):
        self.csv.write_text("id,start,end,assets\nx,1,48,<script>\n")
        self.assertEqual(self.check("--shots-csv", self.csv, "--html", self.html)[0], 1)
        self.assertIn("&lt;script&gt;", self.html.read_text())

    def test_no_overwrite(self):
        self.html.write_text("keep")
        code, report = self.check("--html", self.html)
        self.assertEqual(code, 2)
        self.assertFalse(report["ok"])
        self.assertEqual(self.html.read_text(), "keep")

    def test_read_only_scan(self):
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(sequence(self.args + ["--check"]), 0)
        self.assertTrue(json.loads(out.getvalue())["ok"])
        self.assertFalse((self.root / "sequence.json").exists())

    def test_missing_first(self):
        (self.root / "ball-001.png").unlink()
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(sequence(self.args + ["--check"]), 1)
        self.assertIn("ball-001.png", out.getvalue())

    def test_palette(self):
        image = Image.new("P", (128, 128))
        image.putpalette([0, 0, 0, 255, 255, 255])
        image.putpixel((1, 1), 1)
        path = self.root / "ball-001.png"
        image.save(path, transparency=0)
        self.assertFalse(validate(self.data, self.root))
        image.save(path)
        self.assertIn("no transparent", str(validate(self.data, self.root)))
