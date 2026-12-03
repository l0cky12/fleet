#!/usr/bin/env python3
"""Deploy this repo's skills and global rules into each agent on this machine.

Default mode symlinks to the repo checkout so `git pull` updates skills.
Targets are rows in TARGETS; add an agent by adding a row.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
LOCKY = SKILLS / "locky"
RULES = REPO / "rules" / "AGENTS.md"

# Where each agent reads its global rules file. Claude is not here: its
# ~/.claude/CLAUDE.md holds personal settings too, so it imports RULES instead.
RULE_LINKS = {"codex": ".codex/AGENTS.md", "grok": ".grok/AGENTS.md"}
CLAUDE_IMPORT = f"@{RULES}"
CLAUDE_BLOCK = f"\n## Fleet rules\n\n{CLAUDE_IMPORT}\n"

# Earlier wins when two selected skills share a name.
PRECEDENCE = ["custom", "mattpocock-skills", "pstack", "council", "codex-loose"]

PLUGINS = [
    (["claude", "plugin", "marketplace", "add", "michael-denyer/pstack-claude"],
     ["claude", "plugin", "install", "pstack@pstack-claude"]),
    (["claude", "plugin", "marketplace", "add", "anthropics/claude-plugins-official"],
     ["claude", "plugin", "install", "mattpocock-skills@claude-plugins-official"]),
]


def home() -> Path:
    return Path.home()


@dataclass(frozen=True)
class Target:
    name: str
    detect: Callable[[], bool]
    skills_dir: Callable[[], Path]
    groups: frozenset  # "custom" or a vendor pack name
    # Names this target must not link, given the dir it will write into.
    exclude: Callable[[Path], set] = lambda d: set()
    # True when another target already makes this one redundant.
    redundant: Callable[[set], bool] = lambda selected: False


def on_path_or_dir(binary: str, rel: str) -> Callable[[], bool]:
    return lambda: shutil.which(binary) is not None or (home() / rel).is_dir()


def hermes_originals(fleet_dir: Path) -> set:
    # The hermes machine holds the original skills; linking ours would shadow them.
    root = home() / ".hermes" / "skills"
    names = set()
    for dirpath, dirnames, files in os.walk(root):
        here = Path(dirpath)
        if here == fleet_dir:
            dirnames[:] = []
            continue
        if "SKILL.md" in files and not here.is_symlink():
            names.add(here.name)
    return names


TARGETS = [
    Target("claude", on_path_or_dir("claude", ".claude"),
           lambda: home() / ".claude" / "skills",
           frozenset({"custom", "council"})),
    Target("codex", on_path_or_dir("codex", ".codex"),
           lambda: home() / ".codex" / "skills",
           frozenset(PRECEDENCE)),
    Target("grok", on_path_or_dir("grok", ".grok"),
           lambda: home() / ".grok" / "skills",
           frozenset({"custom"}),
           # Grok scans ~/.claude/skills itself.
           redundant=lambda selected: "claude" in selected
           or (home() / ".claude" / "skills").is_dir()),
    Target("hermes", lambda: (home() / ".hermes").is_dir(),
           lambda: home() / ".hermes" / "skills" / "fleet",
           frozenset({"custom"}),
           exclude=hermes_originals),
]


def load_manifest() -> list:
    return json.loads((SKILLS / "manifest.json").read_text())


def load_locky() -> list:
    return [
        {"name": skill.parent.name, "kind": "custom",
         "path": skill.parent.relative_to(SKILLS).as_posix()}
        for skill in sorted(LOCKY.glob("*/SKILL.md"))
    ]


def group_of(entry: dict) -> str:
    return "custom" if entry["kind"] == "custom" else entry["pack"]


def select(target: Target, manifest: list) -> tuple:
    """Return ({name: source path}, [collision messages])."""
    chosen: dict = {}
    picked_from: dict = {}
    lost = []
    for entry in sorted(manifest, key=lambda e: PRECEDENCE.index(group_of(e))
                        if group_of(e) in PRECEDENCE else len(PRECEDENCE)):
        g = group_of(entry)
        if g not in target.groups:
            continue
        name = entry["name"]
        if name in chosen:
            lost.append(f"{name}: {g} lost to {picked_from[name]}")
            continue
        chosen[name] = SKILLS / entry["path"]
        picked_from[name] = g
    return chosen, lost


class Runner:
    def __init__(self, args):
        self.copy = args.copy
        self.force = args.force
        self.dry = args.dry_run
        self.locky = args.locky
        self.planned_skills: set[Path] = set()
        self.stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    def say(self, msg: str):
        print(("[dry-run] " if self.dry else "") + msg)

    def place(self, agent: str, dest: Path, src: Path, counts: Counter):
        is_link = dest.is_symlink()
        current = Path(os.path.realpath(dest)) if is_link else None
        if current and current.is_relative_to(LOCKY) and not self.locky:
            self.say(f"skip {dest}: Locky is installed")
            counts["skipped"] += 1
            return
        if current and (not self.locky or current.is_relative_to(SKILLS)):
            if not self.copy and os.readlink(dest) == str(src):
                counts["unchanged"] += 1
                return
            self.say(f"replace {dest}")
            if not self.dry:
                dest.unlink()
            counts["replaced"] += 1
        elif is_link or dest.exists():
            if not self.force:
                self.say(f"skip {dest}: real path exists (use --force to back it up)")
                counts["skipped"] += 1
                return
            backup = home() / ".fleet-backup" / self.stamp / agent / dest.name
            self.say(f"backup {dest} -> {backup}")
            if not self.dry:
                backup.parent.mkdir(parents=True, exist_ok=True)
                if is_link:
                    target = dest.parent.resolve() / os.readlink(dest)
                    backup.symlink_to(target, target_is_directory=dest.is_dir())
                    dest.unlink()
                else:
                    shutil.move(str(dest), str(backup))
            counts["linked"] += 1
        else:
            counts["linked"] += 1
        if self.dry:
            if self.locky:
                self.planned_skills.add(dest)
            self.say(f"{'copy' if self.copy else 'link'} {dest} <- {src}")
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        if self.copy and src.is_dir():
            shutil.copytree(src, dest, symlinks=True)
        elif self.copy:
            shutil.copy2(src, dest)
        else:
            dest.symlink_to(src)


def uninstall(target: Target, dry: bool, locky: bool) -> str:
    d = target.skills_dir()
    removed = 0
    if d.is_dir():
        for entry in sorted(d.iterdir()):
            if not entry.is_symlink():
                continue
            source = Path(os.path.realpath(entry))
            if not source.is_relative_to(SKILLS) or locky != source.is_relative_to(LOCKY):
                continue
            if dry:
                print(f"[dry-run] unlink {entry}")
            else:
                entry.unlink()
            removed += 1
    return f"{target.name}: removed {removed}"


def install(target: Target, manifest: list, runner: Runner) -> str:
    chosen, lost = select(target, manifest)
    d = target.skills_dir()
    skip = target.exclude(d)
    counts: Counter = Counter()
    for name in sorted(chosen):
        if name in skip:
            counts["skipped"] += 1
            runner.say(f"skip {name}: original already under ~/.hermes/skills")
            continue
        runner.place(target.name, d / name, chosen[name], counts)
    for msg in lost:
        print(f"  collision, {msg}")
    return (f"{target.name}: {counts['linked']} linked, {counts['replaced']} replaced, "
            f"{counts['unchanged']} unchanged, {counts['skipped']} skipped, "
            f"{len(lost)} collisions")


def claude_md() -> Path:
    return home() / ".claude" / "CLAUDE.md"


def install_rules(names: set, runner: Runner):
    counts: Counter = Counter()
    for agent, rel in RULE_LINKS.items():
        if agent in names:
            runner.place(agent, home() / rel, RULES, counts)
    if "claude" in names:
        path = claude_md()
        text = path.read_text() if path.exists() else ""
        if CLAUDE_IMPORT in text.splitlines():
            counts["unchanged"] += 1
        else:
            runner.say(f"add {CLAUDE_IMPORT} to {path}")
            counts["linked"] += 1
            if not runner.dry:
                path.parent.mkdir(parents=True, exist_ok=True)
                sep = "" if text.endswith("\n") or not text else "\n"
                path.write_text(text + sep + CLAUDE_BLOCK)
    print(f"rules: {counts['linked']} linked, {counts['replaced']} replaced, "
          f"{counts['unchanged']} unchanged, {counts['skipped']} skipped")


def uninstall_rules(names: set, dry: bool) -> str:
    removed = 0
    for agent, rel in RULE_LINKS.items():
        link = home() / rel
        if agent in names and link.is_symlink() and os.path.realpath(link) == str(RULES):
            print(("[dry-run] " if dry else "") + f"unlink {link}")
            if not dry:
                link.unlink()
            removed += 1
    path = claude_md()
    if "claude" in names and path.exists() and CLAUDE_BLOCK in path.read_text():
        print(("[dry-run] " if dry else "") + f"remove {CLAUDE_IMPORT} from {path}")
        if not dry:
            path.write_text(path.read_text().replace(CLAUDE_BLOCK, ""))
        removed += 1
    return f"rules: removed {removed}"


def install_plugins(dry: bool):
    if shutil.which("claude") is None:
        print("plugins: claude not on PATH, skipping")
        return
    for cmds in PLUGINS:
        for cmd in cmds:
            print(("[dry-run] " if dry else "") + "run " + " ".join(cmd))
            if not dry:
                subprocess.run(cmd, check=False)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--agents", help="comma-separated subset of: "
                   + ",".join(t.name for t in TARGETS))
    p.add_argument("--copy", action="store_true", help="copy instead of symlink")
    p.add_argument("--force", action="store_true",
                   help="move existing real dirs to ~/.fleet-backup/<ts>/ first")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--uninstall", action="store_true",
                   help="remove symlinks that point into this repo")
    p.add_argument("--plugins", action="store_true",
                   help="also install pstack and mattpocock-skills as Claude Code plugins")
    p.add_argument("--locky", action="store_true",
                   help="install or uninstall only Locky skills, without changing global rules")
    args = p.parse_args()
    if args.locky and args.plugins:
        p.error("--locky and --plugins must be run separately")

    known = {t.name for t in TARGETS}
    wanted = set(args.agents.split(",")) if args.agents else None
    if wanted and wanted - known:
        p.error(f"unknown agents: {', '.join(sorted(wanted - known))}")
    selected = [t for t in TARGETS if (t.name in wanted if wanted else t.detect())]
    if not selected:
        print("no agents detected; pass --agents to force")
        return 1

    names = {t.name for t in selected}
    if args.uninstall:
        for t in selected:
            print(uninstall(t, args.dry_run, args.locky))
        if not args.locky:
            print(uninstall_rules(names, args.dry_run))
        return 0

    manifest = load_locky() if args.locky else load_manifest()
    runner = Runner(args)
    for t in selected:
        entries = manifest
        if t.redundant(names):
            if args.locky:
                shared = home() / ".claude/skills"
                entries = [entry for entry in manifest
                           if shared / entry["name"] not in runner.planned_skills
                           and not (shared / entry["name"] / "SKILL.md").is_file()]
            else:
                entries = []
            if not entries:
                print(f"{t.name}: nothing to do, it already reads ~/.claude/skills")
                continue
        print(install(t, entries, runner))
    if not args.locky:
        install_rules(names, runner)
    if args.plugins:
        install_plugins(args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
