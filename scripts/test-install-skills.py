#!/usr/bin/env python3
"""Check install-skills.py's Grok config step on throwaway home folders."""
import argparse
import importlib.util
import os
import re
import stat
import tempfile
import tomllib
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("install_skills", SCRIPTS / "install-skills.py")
install_skills = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install_skills)

WANT = {"models": {"default": install_skills.GROK_MODEL}, "features": {"campaigns": False}}
OLD = """# my grok settings
[cli]
auto_update = true  # keep this comment

[models]
default = "grok-4.7"
fallback = "grok-4.6"

[endpoints]
api_key = "not-a-real-key"

[features]
other = true
"""


class GrokConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.config = self.home / ".grok" / "config.toml"
        self.config.parent.mkdir()
        install_skills.home = lambda: self.home

    def tearDown(self):
        self.tmp.cleanup()

    def run_step(self, dry=False):
        args = argparse.Namespace(copy=False, force=False, dry_run=dry)
        return install_skills.install_grok_config(install_skills.Runner(args))

    def backups(self):
        return sorted((self.home / ".fleet-backup").glob("*/grok/config.toml"))

    def test_model_matches_the_rules(self):
        rules = install_skills.RULES.read_text(encoding="utf-8")
        self.assertIn(f"For Grok, use `{install_skills.GROK_MODEL}`", rules)

    def test_new_file_gets_both_settings_and_owner_only_mode(self):
        self.assertIn("set models.default, features.campaigns", self.run_step())
        self.assertEqual(tomllib.loads(self.config.read_text()), WANT)
        self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o600)
        self.assertEqual(self.backups(), [])

    def test_existing_file_changes_only_two_lines(self):
        self.config.write_text(OLD)
        os.chmod(self.config, 0o640)
        self.run_step()
        new = self.config.read_text()
        expected = tomllib.loads(OLD)
        expected["models"]["default"] = install_skills.GROK_MODEL
        expected["features"]["campaigns"] = False
        self.assertEqual(tomllib.loads(new), expected)
        removed = set(OLD.splitlines()) - set(new.splitlines())
        added = set(new.splitlines()) - set(OLD.splitlines())
        self.assertEqual(removed, {'default = "grok-4.7"'})
        self.assertEqual(added, {f'default = "{install_skills.GROK_MODEL}"', "campaigns = false"})
        self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o640)
        [backup] = self.backups()
        self.assertEqual(backup.read_text(), OLD)
        self.assertEqual(stat.S_IMODE(backup.stat().st_mode), 0o600)

    def test_second_run_changes_nothing(self):
        self.config.write_text(OLD)
        self.run_step()
        after = self.config.read_bytes()
        self.assertEqual(self.run_step(), "grok config: unchanged")
        self.assertEqual(self.config.read_bytes(), after)
        self.assertEqual(len(self.backups()), 1)

    def test_subtable_only_gets_its_parent_table_added(self):
        self.config.write_text('[features.extra]\nx = 1\n')
        self.run_step()
        data = tomllib.loads(self.config.read_text())
        self.assertEqual(data["features"], {"extra": {"x": 1}, "campaigns": False})
        self.assertEqual(data["models"], WANT["models"])

    def test_dry_run_writes_nothing(self):
        self.config.write_text(OLD)
        self.assertTrue(self.run_step(dry=True).startswith("[dry-run] grok config: set"))
        self.assertEqual(self.config.read_text(), OLD)
        self.assertEqual(self.backups(), [])

    def test_symlinked_config_keeps_its_link(self):
        real = self.home / "dotfiles" / "grok.toml"
        real.parent.mkdir()
        real.write_text(OLD)
        self.config.symlink_to(real)
        self.run_step()
        self.assertTrue(self.config.is_symlink())
        self.assertEqual(tomllib.loads(real.read_text())["models"]["default"],
                         install_skills.GROK_MODEL)

    def test_shapes_it_cannot_edit_safely_are_left_alone(self):
        for text in ['models.default = "grok-4.7"\n',  # dotted key, no [models] header
                     'models = { default = "grok-4.7" }\n',  # inline table
                     '[models]\ndefault = [\n"grok-4.7"]\n',  # value spans lines
                     'models = "grok-4.7"\n',  # not a table
                     '[models\n']:  # does not parse
            with self.subTest(text=text):
                self.config.write_text(text)
                self.assertIn("grok config: skipped", self.run_step())
                self.assertEqual(self.config.read_text(), text)
                self.assertEqual(self.backups(), [])

    def test_file_that_is_not_utf8_is_left_alone(self):
        self.config.write_bytes(b'[models]\ndefault = "\xff"\n')
        self.assertIn("grok config: skipped", self.run_step())
        self.assertEqual(self.config.read_bytes(), b'[models]\ndefault = "\xff"\n')

    def test_already_set_reports_unchanged(self):
        self.config.write_text(f'[models]\ndefault = "{install_skills.GROK_MODEL}"\n'
                               "[features]\ncampaigns = false\n")
        self.assertEqual(self.run_step(), "grok config: unchanged")

    def test_wrong_type_is_fixed(self):
        self.config.write_text(f'[models]\ndefault = "{install_skills.GROK_MODEL}"\n'
                               '[features]\ncampaigns = 0\n')
        self.assertIn("set features.campaigns", self.run_step())
        self.assertIs(tomllib.loads(self.config.read_text())["features"]["campaigns"], False)

    def test_no_secret_value_in_output(self):
        self.config.write_text(OLD)
        self.assertNotRegex(self.run_step(), re.escape("not-a-real-key"))


if __name__ == "__main__":
    unittest.main()
