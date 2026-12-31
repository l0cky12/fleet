#!/usr/bin/env python3
"""Check that the manifest and skills/README.md match the skill folders."""
import json
import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"


def folders():
    return {p.parent.name for p in SKILLS.glob("*/SKILL.md")}


def read(name):
    return (SKILLS / name).read_text(encoding="utf-8")


class CatalogTest(unittest.TestCase):
    def test_manifest_lists_every_skill_folder_once(self):
        names = [entry["path"] for entry in json.loads(read("manifest.json"))]
        self.assertEqual(sorted(n for n in set(names) if names.count(n) > 1), [], "skills listed twice")
        self.assertEqual(sorted(folders() - set(names)), [], "skill folders missing from manifest.json")
        self.assertEqual(sorted(set(names) - folders()), [], "manifest entries with no skill folder")

    def test_liam_mode_resources_are_reachable(self):
        root = SKILLS / "liam-mode"
        targets = re.findall(r"\]\(([^)]+)\)", read("liam-mode/SKILL.md"))
        resources = {str(p.relative_to(root)) for p in root.glob("*/*.md")}
        self.assertTrue(resources)
        self.assertEqual(set(targets), resources)
        for path in resources:
            self.assertTrue((root / path).read_text(encoding="utf-8").strip())

    def test_liam_mode_routes_every_fleet_principle(self):
        available = {p.parent.name for p in SKILLS.glob("principle-*/SKILL.md")}
        triggers = re.findall(r"^- `([a-z-]+)` — ", read("liam-mode/SKILL.md"), re.M)
        self.assertTrue(available)
        self.assertCountEqual(["principle-" + name for name in triggers], available)

    def test_liam_mode_core_skills_ship_in_fleet(self):
        core = ["unslop", "deslop", "technical-writing", "architect", "swarm", "arena", "interrogate"]
        text = "".join(p.read_text(encoding="utf-8") for p in (SKILLS / "liam-mode").rglob("*.md"))
        for name in core:
            self.assertIn(name, folders(), f"{name} must ship in Fleet so Liam Mode works without pstack")
            self.assertIn(f"`{name}`", text, f"liam-mode never routes to {name}")
            body = read(f"{name}/SKILL.md")
            for stale in ("pstack-models.md", "platform mapping", "poteto-mode"):
                self.assertNotIn(stale, body, f"{name} still depends on pstack: {stale}")

    def test_readme_lists_every_manifest_skill(self):
        manifest = json.loads(read("manifest.json"))
        readme = read("README.md")
        for entry in manifest:
            self.assertIn(f"[`{entry['name']}`]", readme, "skills/README.md is missing a manifest skill")
        self.assertIn(f"## Skills ({len(manifest)})", readme)


if __name__ == "__main__":
    unittest.main()
