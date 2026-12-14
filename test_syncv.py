"""Generate a fictional CV and validate annotations without external services."""
import json
import os
from unittest.mock import MagicMock, patch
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
    @patch.dict(os.environ, {}, clear=True)
    def test_claude_defaults_and_missing_year(self):
        from cv import CV, CandidateCareer, CandidatePublication

        base = CLI.parent / "example"
        cv = CV(str(base / "pdf/theo_finch.pdf"))
        publications = CandidatePublication.model_validate_json(
            (base / "json/theo_finch.json").read_bytes())
        career = CandidateCareer(name=publications.name, email=publications.email,
                                 job="faculty", year=None, funding="N/A")
        sdk = MagicMock()
        client = sdk.Anthropic.return_value
        parse = client.beta.messages.parse
        parse.return_value.parsed_output = publications
        client.messages.create.return_value.content = [MagicMock(text="0")]
        with patch.dict(sys.modules, {"anthropic": sdk}):
            cv.extract_publication()
            parse.return_value.parsed_output = career
            cv.extract_personal_information()
            for venue in ("CCS", "USENIX", "NDSS", "Oakland", "Crypto", "EuroCrypt"):
                cv.count_venue(venue)
        self.assertEqual([c.kwargs["output_format"] for c in parse.call_args_list],
                         [CandidatePublication, CandidateCareer])
        for call in parse.call_args_list + client.messages.create.call_args_list:
            self.assertEqual(call.kwargs["model"], "claude-sonnet-4-6")
        cv.url, cv.citation, cv.citation_validate = "", 0, True
        self.assertEqual(cv.synthesize()[3:5], ["", ""])

    def test_examples(self):
        base = CLI.parent / "example"
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            subprocess.run([sys.executable, str(CLI), "highlight", base / "pdf",
                            base / "json", out], check=True)
            for stem, count in [("mira_vale", 8), ("theo_finch", 6)]:
                with fitz.open(out / (stem + "_highlighted.pdf")) as doc:
                    self.assertEqual(len(doc), 1)
                    self.assertEqual(sum(1 for page in doc for a in page.annots()), count)
            subprocess.run([sys.executable, CLI.with_name("counts.py"), base / "json",
                            out / "counts.csv"], check=True)
            self.assertEqual((out / "counts.csv").read_text(), (base / "counts.csv").read_text())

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
