#!/usr/bin/env python3
"""Check that the skill catalogs and locky-help match the skill folders."""
import json
import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"
LOCKY_HELP_MAX_BYTES = 750


def folders():
    return {p.parent.name for p in SKILLS.glob("*/SKILL.md")}


def read(name):
    return (SKILLS / name).read_text(encoding="utf-8")


class CatalogTest(unittest.TestCase):
    def test_html_catalog_has_one_row_per_skill(self):
        rows = re.findall(r"<tr><td><code>\$([a-z0-9-]+)</code>", read("locky-skills.html"))
        self.assertEqual(sorted(n for n in set(rows) if rows.count(n) > 1), [], "skills with two rows")
        self.assertEqual(sorted(folders() - set(rows)), [], "skill folders missing from locky-skills.html")
        self.assertEqual(sorted(set(rows) - folders()), [], "rows in locky-skills.html with no skill folder")

    def test_manifest_entries_exist_and_readme_lists_them(self):
        manifest = json.loads(read("manifest.json"))
        readme = read("README.md")
        for entry in manifest:
            self.assertTrue((SKILLS / entry["path"] / "SKILL.md").is_file(), entry["path"])
            self.assertIn(f"[`{entry['name']}`]", readme, "skills/README.md is missing a manifest skill")
        self.assertIn(f"## Skills ({len(manifest)})", readme)

    def test_locky_help_names_real_skills_and_stays_short(self):
        text = read("locky-help/SKILL.md")
        named = set(re.findall(r"`\$([a-z0-9-]+)`", text))
        self.assertEqual(sorted(named - folders()), [], "locky-help names a skill that does not exist")
        self.assertLessEqual(len(text.encode()), LOCKY_HELP_MAX_BYTES)


if __name__ == "__main__":
    unittest.main()
