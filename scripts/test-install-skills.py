#!/usr/bin/env python3
"""Check install-skills.py on throwaway home folders."""
import argparse
import importlib.util
import os
import re
import stat
import tempfile
import tomllib
import unittest
from unittest import mock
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

    def runner(self, dry=False):
        args = argparse.Namespace(copy=False, force=False, dry_run=dry)
        return install_skills.Runner(args)

    def run_step(self, dry=False, runner=None):
        return install_skills.install_grok_config(runner or self.runner(dry))

    def backups(self):
        return sorted((self.home / ".fleet-backup").glob("*/grok/config.toml*"))

    def leftovers(self):
        return sorted(self.config.parent.glob("*.fleet-tmp"))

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
        self.assertEqual(self.leftovers(), [])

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
                     'note = """\n[models]\ndefault = "grok-4.7"\n"""\n',  # looks like a table
                     '[models\n']:  # does not parse
            with self.subTest(text=text):
                self.config.write_text(text)
                self.assertIn("grok config: skipped", self.run_step())
                self.assertEqual(self.config.read_text(), text)
                self.assertEqual(self.backups(), [])
                self.assertEqual(self.leftovers(), [])

    def test_file_that_is_not_utf8_is_left_alone(self):
        self.config.write_bytes(b'[models]\ndefault = "\xff"\n')
        self.assertIn("grok config: skipped", self.run_step())
        self.assertEqual(self.config.read_bytes(), b'[models]\ndefault = "\xff"\n')

    def test_file_saved_during_the_edit_is_left_alone(self):
        for owner, name in [(install_skills.tempfile, "mkstemp"), (install_skills, "save_backup")]:
            with self.subTest(during=name):
                self.config.write_text(OLD)
                real = getattr(owner, name)

                def grok_saves_first(*args, real=real, **kwargs):
                    self.config.write_text(OLD + "late = true\n")
                    return real(*args, **kwargs)

                with mock.patch.object(owner, name, grok_saves_first):
                    self.assertIn("changed during the edit", self.run_step())
                self.assertEqual(self.config.read_text(), OLD + "late = true\n")
                self.assertEqual(self.backups(), [])
                self.assertEqual(self.leftovers(), [])

    def test_long_file_name_behind_a_link_still_works(self):
        real = self.home / ("g" * 240 + ".toml")
        real.write_text(OLD)
        self.config.symlink_to(real)
        self.assertIn("grok config: set", self.run_step())
        self.assertEqual(tomllib.loads(real.read_text())["models"]["default"],
                         install_skills.GROK_MODEL)

    def test_leftover_temp_link_is_not_followed(self):
        victim = self.home / "victim.txt"
        victim.write_text("keep me")
        (self.config.parent / "config.toml.fleet-tmp").symlink_to(victim)
        self.config.write_text(OLD)
        self.run_step()
        self.assertEqual(victim.read_text(), "keep me")
        self.assertFalse(self.config.is_symlink())
        self.assertEqual(tomllib.loads(self.config.read_text())["models"]["default"],
                         install_skills.GROK_MODEL)

    def test_paths_it_cannot_read_are_skipped_not_raised(self):
        self.config.mkdir()  # a folder where the file should be
        self.assertIn("grok config: skipped", self.run_step())
        self.config.rmdir()
        self.config.symlink_to(self.config)  # a link to itself
        self.assertIn("grok config: skipped", self.run_step())
        self.assertTrue(self.config.is_symlink())

    def test_two_changes_in_one_run_keep_both_backups(self):
        runner = self.runner()
        self.config.write_text(OLD)
        self.run_step(runner=runner)
        self.config.write_text(OLD.replace("other = true", "other = false"))
        self.assertIn("backup", self.run_step(runner=runner))
        self.assertEqual([b.read_text() for b in self.backups()],
                         [OLD, OLD.replace("other = true", "other = false")])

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



class PruneTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "skills"
        self.dir.mkdir()
        self.outside = Path(self.tmp.name) / "elsewhere"
        self.outside.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_prune(self, dry=False, force=False):
        args = argparse.Namespace(copy=False, force=force, dry_run=dry)
        counts = install_skills.Counter()
        with mock.patch.object(install_skills, "home", return_value=Path(self.tmp.name)):
            install_skills.prune(self.dir, "claude", install_skills.Runner(args), counts)
        return counts["pruned"]

    def make_links(self):
        (self.dir / "gone").symlink_to(install_skills.SKILLS / "no-such-skill")
        (self.dir / "live").symlink_to(install_skills.SKILLS / "council")
        (self.dir / "foreign").symlink_to(self.outside / "missing")
        (self.dir / "real").mkdir()

    def test_removes_only_broken_links_into_fleet_skills(self):
        self.make_links()
        self.assertEqual(self.run_prune(), 1)
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["foreign", "live", "real"])

    def test_dry_run_changes_nothing(self):
        self.make_links()
        self.assertEqual(self.run_prune(dry=True), 1)
        self.assertTrue((self.dir / "gone").is_symlink())

    def test_missing_folder_is_fine(self):
        self.dir.rmdir()
        self.assertEqual(self.run_prune(), 0)

    def test_follows_symlinks_before_dotdot(self):
        # normpath would read this as SKILLS/gone; the real target is elsewhere.
        deep = self.outside / "a" / "b"
        deep.mkdir(parents=True)
        (Path(self.tmp.name) / "hop").symlink_to(deep)
        rel = os.path.relpath(install_skills.SKILLS / "gone", self.tmp.name)
        (self.dir / "personal").symlink_to(f"{self.tmp.name}/hop/../{rel}")
        self.assertEqual(self.run_prune(), 0)
        self.assertTrue((self.dir / "personal").is_symlink())

    def test_prunes_link_through_a_symlinked_checkout(self):
        alias = Path(self.tmp.name) / "fleet-alias"
        alias.symlink_to(install_skills.REPO)
        (self.dir / "gone").symlink_to(alias / "skills" / "no-such-skill")
        self.assertEqual(self.run_prune(), 1)
        self.assertFalse((self.dir / "gone").is_symlink())

    def make_copy(self, name):
        (self.dir / name).mkdir()
        (self.dir / name / "SKILL.md").write_text("old copy\n")

    def test_retired_copy_needs_force(self):
        self.make_copy("locky-mode")
        self.make_copy("sharpen")  # removed in an earlier PR
        self.make_copy("my-own")
        self.assertEqual(self.run_prune(), 0)
        self.assertTrue((self.dir / "locky-mode" / "SKILL.md").is_file())
        self.assertEqual(self.run_prune(force=True), 2)
        self.assertEqual([p.name for p in self.dir.iterdir()], ["my-own"])
        backups = list(Path(self.tmp.name, ".fleet-backup").glob("*/claude/locky-mode/SKILL.md"))
        self.assertEqual(len(backups), 1)


    def test_retired_list_names_no_current_skill(self):
        current = {p.parent.name for p in install_skills.SKILLS.glob("*/SKILL.md")}
        self.assertTrue(install_skills.retired())
        self.assertEqual(install_skills.retired() & current, set())


class AntigravityTest(unittest.TestCase):
    def test_links_skills_where_agy_and_t3_profiles_read_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            install_skills.home = lambda: Path(tmp)
            [target] = [t for t in install_skills.TARGETS if t.name == "antigravity"]
            args = argparse.Namespace(copy=False, force=False, dry_run=False)
            runner = install_skills.Runner(args)
            install_skills.install(target, install_skills.load_manifest(), runner)
            skill = Path(tmp) / ".gemini" / "config" / "skills" / "liam-mode" / "SKILL.md"
            self.assertTrue(skill.is_file())
            again = install_skills.install(target, install_skills.load_manifest(), runner)
            self.assertIn("antigravity: 0 linked, 0 replaced", again)


class RetireTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        install_skills.home = lambda: self.home
        for name in ("emilkowalski-skills/skills/animate", "emilkowalski-skills/skills/break-ui",
                     "replica-skill/replica-recon", "ui-ux-pro-max-skill/.claude/skills/brand"):
            source = self.home / ".fleet" / "packs" / name
            source.mkdir(parents=True)
            for agent in (".claude", ".codex", ".cursor"):
                d = self.home / agent / "skills"
                d.mkdir(parents=True, exist_ok=True)
                (d / source.name).symlink_to(source, target_is_directory=True)
        (self.home / ".gemini" / "skills" / "animate").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def names(self, agent):
        return sorted(p.name for p in (self.home / agent / "skills").iterdir())

    def runner(self, dry=False):
        return install_skills.Runner(argparse.Namespace(copy=False, force=False, dry_run=dry))

    def test_moves_retired_links_for_every_agent_and_keeps_the_rest(self):
        self.assertIn("9 moved", install_skills.retire_pack_skills(self.runner()))
        for agent in (".claude", ".codex", ".cursor"):
            self.assertEqual(self.names(agent), ["break-ui"])
        self.assertEqual(self.names(".gemini"), ["animate"])
        saved = list((self.home / ".fleet-backup").glob("*/.cursor_skills/*"))
        self.assertEqual(sorted(p.name for p in saved), ["animate", "brand", "replica-recon"])
        self.assertTrue(all(p.is_dir() for p in saved))
        self.assertIn(" 0 moved", install_skills.retire_pack_skills(self.runner()))

    def test_dry_run_moves_nothing(self):
        install_skills.retire_pack_skills(self.runner(dry=True))
        self.assertEqual(len(self.names(".claude")), 4)

    def test_turns_off_only_enabled_retired_plugins(self):
        on, off = install_skills.RETIRED_PLUGINS
        (self.home / ".claude" / "settings.json").write_text(
            '{"enabledPlugins": {"%s": true, "%s": false, "other@x": true}}' % (on, off))
        with mock.patch.object(install_skills.shutil, "which", return_value="claude"), \
                mock.patch.object(install_skills.subprocess, "run") as run:
            run.return_value.returncode = 0
            self.assertEqual(install_skills.disable_plugins(False), 0)
        self.assertEqual([c.args[0][3] for c in run.call_args_list], [on])

    def test_skip_list_covers_every_retired_skill_in_an_installed_pack(self):
        text = (SCRIPTS.parent / "INSTALL.md").read_text(encoding="utf-8")
        skip = re.search(r'local skip="([^"]*)"', text)[1].split()
        for name in install_skills.RETIRED_PACK_SKILLS["emilkowalski-skills"]:
            self.assertIn(f"emilkowalski-skills/{name}", skip)


class RedundantGrokTest(unittest.TestCase):
    def test_prunes_grok_even_when_claude_covers_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".claude" / "skills").mkdir(parents=True)
            grok = home / ".grok" / "skills"
            grok.mkdir(parents=True)
            (grok / "gone").symlink_to(install_skills.SKILLS / "no-such-skill")
            argv = ["install-skills.py", "--agents", "grok,claude"]
            with mock.patch.object(install_skills, "home", return_value=home), \
                 mock.patch.object(install_skills, "install_rules"), \
                 mock.patch.object(install_skills, "install_grok_config", return_value=""), \
                 mock.patch("sys.argv", argv):
                install_skills.main()
            self.assertFalse((grok / "gone").is_symlink())


class RuleLinksTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve()
        self.rules = self.home / "fleet" / "rules" / "AGENTS.md"
        self.rules.parent.mkdir(parents=True)
        self.codex = self.home / ".codex" / "AGENTS.md"
        self.grok = self.home / ".grok" / "AGENTS.md"
        for link in (self.codex, self.grok):
            link.parent.mkdir()
        for name, value in [("home", lambda: self.home), ("RULES", self.rules)]:
            patch = mock.patch.object(install_skills, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def run_step(self, dry=False):
        args = argparse.Namespace(copy=False, force=False, dry_run=dry)
        install_skills.install_rules({"codex", "grok"}, install_skills.Runner(args))

    def test_links_the_rules_when_the_file_exists(self):
        self.rules.write_text("rules\n")
        self.run_step()
        self.assertEqual(self.codex.read_text(), "rules\n")
        self.assertEqual(self.grok.read_text(), "rules\n")

    def test_no_rules_file_removes_only_links_to_it(self):
        self.codex.symlink_to(self.rules)
        self.grok.write_text("my own\n")
        self.run_step(dry=True)
        self.assertTrue(self.codex.is_symlink())
        self.run_step()
        self.assertFalse(self.codex.is_symlink())
        self.assertEqual(self.grok.read_text(), "my own\n")

    def test_no_rules_file_makes_no_links(self):
        self.run_step()
        self.assertFalse(self.codex.is_symlink())
        self.assertFalse(self.grok.is_symlink())


class ClaudeRulesTest(unittest.TestCase):
    REVIEW = "## Code review\n\nReview agent-authored changes with thermos.\n\n- One rule.\n"
    FLEET = "\n## Fleet rules\n\n@/home/me/fleet/rules/AGENTS.md\n"
    PSTACK = "\n## pstack models\n\n@/home/me/.claude/pstack-models.md\n"
    OWN = "\n## My lock\n\nNever remove this.\n\n- `a`: keep\n"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.path = self.home / ".claude" / "CLAUDE.md"
        self.path.parent.mkdir()
        patch = mock.patch.object(install_skills, "home", return_value=self.home)
        patch.start()
        self.addCleanup(patch.stop)

    def run_step(self, text=None, dry=False):
        if text is not None:
            self.path.write_text(text)
        args = argparse.Namespace(copy=False, force=False, dry_run=dry)
        install_skills.install_rules({"claude"}, install_skills.Runner(args))

    def backups(self):
        return list((self.home / ".fleet-backup").glob("*/claude/CLAUDE.md"))

    def test_deletes_a_file_with_only_fleet_text(self):
        text = self.REVIEW + self.FLEET + self.PSTACK
        self.run_step(text)
        self.assertFalse(self.path.exists())
        self.assertEqual([b.read_text() for b in self.backups()], [text])
        self.run_step()
        self.assertFalse(self.path.exists())

    def test_keeps_the_owners_sections(self):
        self.run_step("# Personal settings\n\n" + self.REVIEW + self.FLEET + self.OWN)
        self.assertEqual(self.path.read_text(), "# Personal settings\n" + self.OWN)

    def test_leaves_a_personal_file_alone(self):
        self.run_step("## Code review\n\nMy own rules.\n" + self.OWN)
        self.assertEqual(self.path.read_text(), "## Code review\n\nMy own rules.\n" + self.OWN)
        self.assertEqual(self.backups(), [])

    def test_dry_run_changes_nothing(self):
        self.run_step(self.FLEET, dry=True)
        self.assertEqual(self.path.read_text(), self.FLEET)
        self.assertEqual(self.backups(), [])


if __name__ == "__main__":
    unittest.main()
