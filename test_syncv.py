"""Generate a fictional CV and validate annotations without external services."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import fitz

CLI = Path(__file__).with_name("main.py")


def demo(root):
    pdf = root / "pdf"
    cache = root / "json"
    pdf.mkdir(parents=True)
    cache.mkdir()
    entries = []
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 70), "Example Researcher - Selected Publications", fontsize=16)
        for index, (title, venue) in enumerate([
            ("Measuring Example Clouds", "Example Systems Conference"),
            ("Counting Paper Moons", "Journal of Fictional Studies"),
        ]):
            page.insert_text((72, 120 + index * 40), title + "   " + venue)
            entries.append(dict(title=title, venue=venue, is_first_author=index == 0,
                                is_top_tier_venue=index == 0))
        doc.save(pdf / "sample.pdf")
    (cache / "sample.json").write_text(json.dumps({"publications": entries}, indent=2))
    return [sys.executable, str(CLI), "highlight", str(pdf), str(cache), str(root / "out")]


class OfflineTest(unittest.TestCase):
    def test_demo(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cmd = demo(root)
            subprocess.run(cmd, check=True)
            target = root / "out/sample_highlighted.pdf"
            with fitz.open(target) as doc:
                page = doc[0]
                marks = [(a.type[1], round(a.colors["stroke"][0], 2)) for a in page.annots()]
                self.assertCountEqual(marks, [(style, color) for style in ("Square", "Highlight")
                                              for color in (0.37, 0.99)])
            before = target.read_bytes()
            subprocess.run(cmd, check=True)
            self.assertEqual(before, target.read_bytes())
            (root / "json/sample.json").write_text('{"publications":[{}]}')
            self.assertEqual(subprocess.run(cmd[:-1] + [str(root / "other")]).returncode, 1)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "demo":
        subprocess.run(demo(Path(sys.argv[2])), check=True)
    else:
        unittest.main()
