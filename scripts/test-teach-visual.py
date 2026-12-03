#!/usr/bin/env python3
"""Check that the teach-visual checker bites, and that its example page passes."""
import runpy
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills/teach-visual"
check = runpy.run_path(str(SKILL / "check_page.py"))["check"]


def problems_for(html):
    with tempfile.TemporaryDirectory() as temp:
        page = Path(temp) / "page.html"
        page.write_text(html, encoding="utf-8")
        return check(str(page))[0]


class TeachVisualTest(unittest.TestCase):
    def test_example_page_passes(self):
        self.assertEqual(problems_for((SKILL / "examples/dns-basics.html").read_text(encoding="utf-8")), [])

    def test_unfilled_template_fails(self):
        found = " ".join(problems_for((SKILL / "template.html").read_text(encoding="utf-8")))
        self.assertIn("TODO", found)
        self.assertIn("comment", found)

    def test_wall_of_text_fails(self):
        html = (SKILL / "examples/dns-basics.html").read_text(encoding="utf-8")
        wall = "<p>" + " ".join(["word"] * 60) + ".</p>"
        found = " ".join(problems_for(html.replace("<p>Click through the steps. Each one adds one server.</p>", wall)))
        self.assertIn("60 words", found)

    def test_outside_file_and_dash_fail(self):
        html = (SKILL / "examples/dns-basics.html").read_text(encoding="utf-8")
        html = html.replace("</head>", '<link rel="stylesheet" href="https://example.com/x.css"></head>')
        html = html.replace("Nobody wants to remember numbers.", "Nobody wants to remember numbers — ever.")
        found = " ".join(problems_for(html))
        self.assertIn("external resource", found)
        self.assertIn("dash", found)


if __name__ == "__main__":
    unittest.main()
