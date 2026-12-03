#!/usr/bin/env python3
"""Check that Fleet keeps Locky separate from the default skill set."""
import io
import json
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parent.parent
LOCKY_SKILL = (REPO / "skills/locky/setup/SKILL.md").read_text()


def install(profile, *args, output=None):
    main = runpy.run_path(str(REPO / "scripts/install-skills.py"))["main"]
    with (
        patch.dict(main.__globals__, {"home": lambda: profile}),
        patch("sys.argv", ["install-skills.py", *args]),
        redirect_stdout(output if output is not None else io.StringIO()),
    ):
        return main()


class LockyTest(unittest.TestCase):
    def test_installed_copies_stay_out_of_default_manifest(self):
        collect = runpy.run_path(str(REPO / "scripts/collect-skills.py"))["main"]

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            profile = root / "profile"
            output = root / "checkout/skills"
            ai_skills = root / "ai-skills"
            for path in (
                ".claude/plugins/cache/pstack-claude/pstack/1",
                ".claude/plugins/cache/claude-plugins-official/mattpocock-skills/1",
                ".claude/skills/council",
            ):
                (profile / path).mkdir(parents=True)

            files = {
                profile / ".claude/skills/synced/1/manifest.json": '{"skills":[]}',
                profile / ".hermes/skills/.bundled_manifest": "",
                profile / ".hermes/skills/.hub/lock.json": '{"installed":{}}',
                profile / ".codex/skills/setup/SKILL.md": LOCKY_SKILL,
                profile / ".hermes/skills/fleet/setup/SKILL.md": LOCKY_SKILL,
                profile / ".codex/skills/how/SKILL.md": "---\nname: how\n---\n",
                ai_skills / "skills/setup/SKILL.md": LOCKY_SKILL,
                output / "locky/setup/SKILL.md": LOCKY_SKILL,
            }
            for path, content in files.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)

            with (
                patch.dict(collect.__globals__, {"HOME": profile, "OUT": output}),
                patch.dict("os.environ", {"AI_SKILLS_DIR": str(ai_skills)}),
                redirect_stdout(io.StringIO()),
            ):
                collect()

            manifest = json.loads((output / "manifest.json").read_text())
            self.assertEqual([skill["name"] for skill in manifest], ["how"])
            self.assertEqual((output / "locky/setup/SKILL.md").read_text(), LOCKY_SKILL)
            self.assertIn("locky/README.md", (output / "README.md").read_text())

    def test_grok_skips_skills_it_can_read_from_claude(self):
        with tempfile.TemporaryDirectory() as temp:
            profile = Path(temp)
            shared = profile / ".claude/skills/how"
            shared.parent.mkdir(parents=True)
            shared.symlink_to(REPO / "skills/locky/how", target_is_directory=True)
            invalid = shared.parent / "locky-mode"
            invalid.mkdir()

            self.assertEqual(install(profile, "--locky", "--agents", "grok"), 0)

            grok = profile / ".grok/skills"
            self.assertFalse((grok / "how").is_symlink())
            self.assertTrue((grok / "locky-mode/SKILL.md").is_file())

    def test_combined_install_gives_grok_the_skill_claude_cannot_install(self):
        with tempfile.TemporaryDirectory() as temp:
            profile = Path(temp)
            blocked = profile / ".claude/skills/how"
            blocked.parent.mkdir(parents=True)
            blocked.symlink_to(profile / "missing")
            args = ("--locky", "--agents", "claude,grok")
            preview = io.StringIO()

            self.assertEqual(install(profile, *args, "--dry-run", output=preview), 0)
            summary, = [line for line in preview.getvalue().splitlines() if line.startswith("grok:")]
            self.assertTrue(summary.startswith("grok: 1 linked,"), summary)
            grok = profile / ".grok/skills"
            self.assertFalse(grok.exists())
            self.assertEqual(install(profile, *args), 0)
            self.assertEqual(blocked.readlink(), profile / "missing")
            self.assertEqual([skill.name for skill in grok.iterdir()], ["how"])
            self.assertTrue((grok / "how/SKILL.md").is_file())

    def test_default_and_locky_uninstall_are_independent(self):
        with tempfile.TemporaryDirectory() as temp:
            profile = Path(temp)
            normal = ("--agents", "codex")
            locky = (*normal, "--locky")
            directory = profile / ".codex/skills"
            shared_name = directory / "how"
            regular_only = directory / "ask-matt"
            self.assertEqual(install(profile, *normal), 0)
            self.assertEqual(shared_name.resolve(), REPO / "skills/how")
            self.assertEqual(install(profile, *locky), 0)
            self.assertEqual(shared_name.resolve(), REPO / "skills/locky/how")
            self.assertEqual(install(profile, *normal), 0)
            self.assertEqual(shared_name.resolve(), REPO / "skills/locky/how")
            self.assertEqual(install(profile, *normal, "--uninstall"), 0)
            self.assertEqual(shared_name.resolve(), REPO / "skills/locky/how")
            self.assertFalse(regular_only.is_symlink())
            self.assertEqual(install(profile, *normal), 0)
            old_link = directory / "locky-how"
            old_link.symlink_to(REPO / "skills/locky/locky-how", target_is_directory=True)
            self.assertEqual(install(profile, *locky, "--uninstall"), 0)
            self.assertFalse(shared_name.is_symlink())
            self.assertFalse(old_link.is_symlink())
            self.assertTrue(regular_only.is_symlink())
            self.assertEqual(install(profile, *normal), 0)
            self.assertEqual(shared_name.resolve(), REPO / "skills/how")

    def test_foreign_symlink_requires_force_and_is_backed_up(self):
        with tempfile.TemporaryDirectory() as temp:
            profile = Path(temp)
            original = profile / "private/locky-mode"
            original.mkdir(parents=True)
            dest = profile / ".codex/skills/locky-mode"
            dest.parent.mkdir(parents=True)
            dest.symlink_to("../../private/locky-mode", target_is_directory=True)
            args = ("--locky", "--agents", "codex")

            self.assertEqual(install(profile, *args), 0)
            self.assertEqual(dest.resolve(), original)
            self.assertEqual(install(profile, *args, "--force"), 0)
            self.assertEqual(dest.resolve(), REPO / "skills/locky/locky-mode")
            backup, = (profile / ".fleet-backup").glob("*/codex/locky-mode")
            self.assertTrue(backup.is_symlink())
            self.assertEqual(backup.resolve(), original)


if __name__ == "__main__":
    unittest.main()
