#!/usr/bin/env python3
"""Deploy this repo's skills and global rules into each agent on this machine.

Default mode symlinks to the repo checkout so `git pull` updates skills.
Targets are rows in TARGETS; add an agent by adding a row.
"""
import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
RULES = REPO / "rules" / "AGENTS.md"

# Where each agent reads its global rules file. RULES may not exist: then
# install_rules() removes the links instead of making them. Claude Code is not here on
# purpose: the owner wants no global CLAUDE.md, so remove_claude_rules() takes
# out what Fleet used to put there.
RULE_LINKS = {"codex": ".codex/AGENTS.md", "grok": ".grok/AGENTS.md"}
CLAUDE_SECTIONS = re.compile(
    r"^## Code review\n+Review agent-authored changes with .*?(?=^#{1,2} |\Z)"
    r"|^## Fleet rules\n+@[^\n]*rules[\\/]AGENTS\.md[ \t]*(?:\n+|\Z)"
    r"|^## pstack models\n+@[^\n]*pstack-models\.md[ \t]*(?:\n+|\Z)",
    re.MULTILINE | re.DOTALL)

# Skills this repo used to ship. A --copy install left real folders for them,
# which prune() cannot tell apart from the owner's own, so it backs them up
# only with --force.
RETIRED_FILE = REPO / "scripts" / "retired-skills.txt"


def retired() -> frozenset:
    lines = RETIRED_FILE.read_text().splitlines()
    return frozenset(l.strip() for l in lines if l.strip() and not l.startswith("#"))

# Earlier wins when two selected skills share a name.
PRECEDENCE = ["custom", "mattpocock-skills", "council", "codex-loose"]

# A server campaign ("grok-4.7-launch") set models.default above config.toml,
# so pinning the model also needs campaigns off.
GROK_MODEL = "grok-4.6"
GROK_SETTINGS = [("models", "default", GROK_MODEL), ("features", "campaigns", False)]

# Claude Code plugins the owner stopped using. --plugins turns them off.
RETIRED_PLUGINS = ["mattpocock-skills@claude-plugins-official",
                   "frontend-design@claude-plugins-official"]

# Pack skills the owner stopped using. None means the whole pack. Links to them
# are moved to ~/.fleet-backup. Packs in INSTALL.md also need the `skip` list there,
# or the next sync links them again.
RETIRED_PACK_SKILLS = {
    "replica-skill": None,
    "ui-ux-pro-max-skill": None,
    "emilkowalski-skills": frozenset({
        "animate", "animate-expo", "animation-performance", "apple-design", "choreograph",
        "emil-design-eng", "find-animation-opportunities", "gestures",
        "improve-animations", "remove-animations"}),
}

# Every folder where an agent on these machines looks for skills.
AGENT_SKILL_DIRS = [
    ".agents/skills", ".claude/skills", ".codex/skills", ".codex-or-*/skills",
    ".config/opencode/skills", ".copilot/skills", ".cursor/skills", ".gemini/skills",
    ".gemini/config/skills",
    ".grok/skills", ".hermes/skills/fleet", ".openclaw/skills", ".pi/agent/skills",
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


def grill_in_agents_dir() -> set:
    # Codex also reads ~/.agents/skills, so a second copy would be listed twice.
    root = home() / ".agents" / "skills"
    return {n for n in ("grill-me", "grilling") if (root / n / "SKILL.md").is_file()}


TARGETS = [
    Target("claude", on_path_or_dir("claude", ".claude"),
           lambda: home() / ".claude" / "skills",
           frozenset({"custom", "council", "mattpocock-skills"})),
    Target("codex", on_path_or_dir("codex", ".codex"),
           lambda: home() / ".codex" / "skills",
           frozenset(PRECEDENCE),
           exclude=lambda d: grill_in_agents_dir()),
    Target("grok", on_path_or_dir("grok", ".grok"),
           lambda: home() / ".grok" / "skills",
           frozenset({"custom"}),
           # Grok scans ~/.claude/skills itself.
           redundant=lambda selected: "claude" in selected
           or (home() / ".claude" / "skills").is_dir()),
    Target("hermes", lambda: (home() / ".hermes").is_dir(),
           lambda: home() / ".hermes" / "skills" / "fleet",
           frozenset({"custom", "mattpocock-skills"}),
           exclude=hermes_originals),
    # The agy CLI reads this folder, and T3 Code points every Antigravity
    # provider's profile at it.
    Target("antigravity", lambda: shutil.which("agy") is not None,
           lambda: home() / ".gemini" / "config" / "skills",
           frozenset({"custom", "council", "mattpocock-skills"})),
]


def load_manifest() -> list:
    # Skills listed in manifest.json, plus any other skills/<name>/SKILL.md,
    # so the collector rewriting the manifest drops none.
    listed = json.loads((SKILLS / "manifest.json").read_text())
    known = {entry["name"] for entry in listed}
    extra = [
        {"name": skill.parent.name, "kind": "custom", "pack": "fleet",
         "path": skill.parent.name}
        for skill in sorted(SKILLS.glob("*/SKILL.md"))
        if skill.parent.name not in known
    ]
    return listed + extra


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
        self.stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    def say(self, msg: str):
        print(("[dry-run] " if self.dry else "") + msg)

    def back_up(self, agent: str, dest: Path):
        backup = home() / ".fleet-backup" / self.stamp / agent / dest.name
        self.say(f"backup {dest} -> {backup}")
        if self.dry:
            return
        backup.parent.mkdir(parents=True, exist_ok=True)
        if dest.is_symlink():
            target = dest.parent.resolve() / os.readlink(dest)
            backup.symlink_to(target, target_is_directory=dest.is_dir())
            dest.unlink()
        else:
            shutil.move(str(dest), str(backup))

    def place(self, agent: str, dest: Path, src: Path, counts: Counter):
        is_link = dest.is_symlink()
        current = Path(os.path.realpath(dest)) if is_link else None
        if current:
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
            self.back_up(agent, dest)
            counts["linked"] += 1
        else:
            counts["linked"] += 1
        if self.dry:
            self.say(f"{'copy' if self.copy else 'link'} {dest} <- {src}")
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        if self.copy and src.is_dir():
            shutil.copytree(src, dest, symlinks=True)
        elif self.copy:
            shutil.copy2(src, dest)
        else:
            dest.symlink_to(src)


def uninstall(target: Target, dry: bool) -> str:
    d = target.skills_dir()
    removed = 0
    if d.is_dir():
        for entry in sorted(d.iterdir()):
            if not entry.is_symlink():
                continue
            source = Path(os.path.realpath(entry))
            if not source.is_relative_to(SKILLS):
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
            runner.say(f"skip {name}: {target.name} already has its own copy")
            continue
        runner.place(target.name, d / name, chosen[name], counts)
    prune(d, target.name, runner, counts)
    for msg in lost:
        print(f"  collision, {msg}")
    return (f"{target.name}: {counts['linked']} linked, {counts['replaced']} replaced, "
            f"{counts['unchanged']} unchanged, {counts['skipped']} skipped, "
            f"{counts['pruned']} pruned, {len(lost)} collisions")


def prune(d: Path, agent: str, runner: Runner, counts: Counter):
    # Remove what this repo placed for skills it no longer ships, so a skill
    # removed upstream does not linger on every machine.
    if not d.is_dir():
        return
    gone = retired()
    for entry in sorted(d.iterdir()):
        if entry.is_symlink():
            if entry.exists():
                continue
            # Resolve the folder the link names, which exists, then add the
            # missing last part. realpath on the whole dangling path stops
            # early on Windows, and normpath reads "x/.." before following x.
            raw = entry.parent / os.readlink(entry)
            target = Path(os.path.realpath(raw.parent)) / raw.name
            if target.parent != SKILLS:
                continue
            runner.say(f"prune {entry}: {target.name} is no longer in fleet")
            if not runner.dry:
                entry.unlink()
            counts["pruned"] += 1
        elif entry.name in gone and (entry / "SKILL.md").is_file():
            if not runner.force:
                runner.say(f"skip {entry}: {entry.name} left fleet, "
                           "use --force to back it up")
                counts["skipped"] += 1
                continue
            runner.back_up(agent, entry)
            counts["pruned"] += 1


def claude_md() -> Path:
    return home() / ".claude" / "CLAUDE.md"


def remove_claude_rules(runner: Runner) -> int:
    """Take Fleet's sections out of ~/.claude/CLAUDE.md; delete it if only headings are left."""
    path = claude_md()
    if not path.is_file():
        return 0
    text = path.read_text(encoding="utf-8")
    rest = CLAUDE_SECTIONS.sub("", text)
    if rest == text:
        return 0
    empty = all(not l.strip() or l.startswith("#") for l in rest.splitlines())
    backup = home() / ".fleet-backup" / runner.stamp / "claude" / path.name
    runner.say(f"backup {path} -> {backup}")
    runner.say(f"delete {path}" if empty else f"remove Fleet's sections from {path}")
    if not runner.dry:
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, backup)
        if empty:
            path.unlink()
        else:
            path.write_text(rest.rstrip() + "\n", encoding="utf-8")
    return 1


def unlink_rules(names: set, runner: Runner) -> int:
    removed = 0
    for agent, rel in RULE_LINKS.items():
        link = home() / rel
        if agent in names and link.is_symlink() and os.path.realpath(link) == str(RULES):
            runner.say(f"unlink {link}")
            if not runner.dry:
                link.unlink()
            removed += 1
    return removed


def install_rules(names: set, runner: Runner):
    counts: Counter = Counter()
    if RULES.is_file():
        for agent, rel in RULE_LINKS.items():
            if agent in names:
                runner.place(agent, home() / rel, RULES, counts)
    else:
        counts["removed"] += unlink_rules(names, runner)
    if "claude" in names:
        counts["removed"] += remove_claude_rules(runner)
    print(f"rules: {counts['linked']} linked, {counts['replaced']} replaced, "
          f"{counts['unchanged']} unchanged, {counts['skipped']} skipped, "
          f"{counts['removed']} removed")


def uninstall_rules(names: set, runner: Runner) -> str:
    removed = unlink_rules(names, runner)
    if "claude" in names:
        removed += remove_claude_rules(runner)
    return f"rules: removed {removed}"


def set_toml_key(text: str, table: str, key: str, value) -> str:
    """Set key in [table] by changing or adding one line; append the table if missing."""
    line = f"{key} = {json.dumps(value)}\n"  # JSON and TOML agree on strings and booleans
    lines = text.splitlines(keepends=True)
    header = re.compile(rf"\s*\[\s*{re.escape(table)}\s*\]\s*(#.*)?$")
    for i, current in enumerate(lines):
        if not header.match(current):
            continue
        end = next((j for j in range(i + 1, len(lines)) if lines[j].lstrip().startswith("[")),
                   len(lines))
        for j in range(i + 1, end):
            if re.match(rf"\s*{re.escape(key)}\s*=", lines[j]):
                lines[j] = line
                return "".join(lines)
        lines.insert(i + 1, line)
        return "".join(lines)
    if not text.strip():
        return f"[{table}]\n{line}"
    return text + ("" if text.endswith("\n") else "\n") + f"\n[{table}]\n{line}"


def save_backup(runner: Runner, data: bytes) -> Path:
    """Copy data into ~/.fleet-backup/<stamp>/grok/ under a name nothing else uses."""
    folder = home() / ".fleet-backup" / runner.stamp / "grok"
    folder.mkdir(parents=True, exist_ok=True)
    n = 0
    while True:
        backup = folder / ("config.toml" if n == 0 else f"config.toml.{n}")
        try:
            # The file can hold API keys, so only the owner may read the backup.
            fd = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            n += 1
            continue
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        return backup


def install_grok_config(runner: Runner) -> str:
    """Pin Grok's default model in ~/.grok/config.toml, touching only GROK_SETTINGS."""
    try:
        import tomllib
    except ModuleNotFoundError:
        return "grok config: skipped, needs Python 3.11 or newer"
    try:
        return edit_grok_config(runner, tomllib)
    except (OSError, RuntimeError) as e:  # RuntimeError is a symlink loop before Python 3.13
        return f"grok config: skipped, {e}"


def edit_grok_config(runner: Runner, tomllib) -> str:
    path = (home() / ".grok" / "config.toml").resolve()  # write through a symlink
    if path.is_symlink():
        return f"grok config: skipped, {path} is a symlink that does not resolve"
    raw = path.read_bytes() if path.exists() else None
    try:
        old = (raw or b"").decode("utf-8")
        want = tomllib.loads(old)
    except (UnicodeDecodeError, tomllib.TOMLDecodeError):
        return f"grok config: skipped, {path} does not parse"
    new, changed = old, []
    for table, key, value in GROK_SETTINGS:
        section = want.setdefault(table, {})
        if not isinstance(section, dict):
            return f"grok config: skipped, {table} in {path} is not a table"
        if type(section.get(key)) is type(value) and section[key] == value:
            continue
        section[key] = value
        new = set_toml_key(new, table, key, value)
        changed.append(f"{table}.{key}")
    if not changed:
        return "grok config: unchanged"
    try:
        safe = tomllib.loads(new) == want  # same file apart from GROK_SETTINGS
    except tomllib.TOMLDecodeError:
        safe = False
    if not safe:
        return f"grok config: skipped, set {', '.join(changed)} in {path} by hand"
    if runner.dry:
        return f"[dry-run] grok config: set {', '.join(changed)} in {path}"
    mode = stat.S_IMODE(path.stat().st_mode) if raw is not None else 0o600
    path.parent.mkdir(parents=True, exist_ok=True)
    # mkstemp makes a new owner-only file under a random name, so it never
    # writes through a link or into a file someone left there. The short
    # prefix keeps the name legal when the config's own name is long.
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix="config.", suffix=".fleet-tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(new.encode("utf-8"))
        os.chmod(tmp, mode)
        backup = None if raw is None else save_backup(runner, raw)
        # If Grok saved a setting since the read, replacing the file would lose
        # it, so check last. A save after this check can still be lost.
        if (path.read_bytes() if path.exists() else None) != raw:
            if backup:
                backup.unlink()
            return f"grok config: skipped, {path} changed during the edit; run again"
        os.replace(tmp, path)
    finally:
        if os.path.lexists(tmp):
            os.unlink(tmp)
    note = "" if backup is None else f" (backup {backup})"
    return f"grok config: set {', '.join(changed)} in {path}{note}"


def is_retired_pack_link(entry: Path) -> bool:
    if not entry.is_symlink():
        return False
    # Compare path parts, not the full path: Windows adds a prefix to link targets.
    parts = Path(os.readlink(entry)).parts
    if "packs" not in parts or ".fleet" not in parts:
        return False
    pack = parts[parts.index("packs") + 1]
    if pack not in RETIRED_PACK_SKILLS:
        return False
    names = RETIRED_PACK_SKILLS[pack]
    return names is None or parts[-1] in names


def retire_pack_skills(runner: Runner) -> str:
    moved = 0
    seen = set()
    for pattern in AGENT_SKILL_DIRS:
        for d in sorted(home().glob(pattern)):
            real = os.path.realpath(d)
            if not d.is_dir() or real in seen:
                continue
            seen.add(real)
            agent = d.relative_to(home()).as_posix().replace("/", "_")
            for entry in sorted(d.iterdir()):
                if is_retired_pack_link(entry):
                    runner.back_up(agent, entry)
                    moved += 1
    return f"retired pack skills: {moved} moved to ~/.fleet-backup"


def disable_plugins(dry: bool) -> int:
    """Turn off RETIRED_PLUGINS. Return how many are still on afterwards."""
    path = home() / ".claude" / "settings.json"
    if not path.is_file():
        return 0
    enabled = json.loads(path.read_text(encoding="utf-8")).get("enabledPlugins", {})
    claude = shutil.which("claude")
    failed = 0
    for name in RETIRED_PLUGINS:
        if enabled.get(name) is not True:
            continue
        print(("[dry-run] " if dry else "") + f"plugins: turn off {name}")
        if dry:
            continue
        if claude is None or subprocess.run(
                [claude, "plugin", "disable", name, "--scope", "user"], check=False).returncode:
            print(f"plugins: could not turn off {name}")
            failed += 1
    return failed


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
                   help="also turn off retired Claude Code plugins")
    args = p.parse_args()

    known = {t.name for t in TARGETS}
    wanted = set(args.agents.split(",")) if args.agents else None
    if wanted and wanted - known:
        p.error(f"unknown agents: {', '.join(sorted(wanted - known))}")
    selected = [t for t in TARGETS if (t.name in wanted if wanted else t.detect())]
    if not selected:
        print("no agents detected; pass --agents to force")
        return 1

    names = {t.name for t in selected}
    runner = Runner(args)
    if args.uninstall:
        for t in selected:
            print(uninstall(t, args.dry_run))
        print(uninstall_rules(names, runner))
        return 0

    manifest = load_manifest()
    for t in selected:
        if t.redundant(names):
            counts: Counter = Counter()
            prune(t.skills_dir(), t.name, runner, counts)
            print(f"{t.name}: nothing to link, it already reads ~/.claude/skills, "
                  f"{counts['pruned']} pruned")
            continue
        print(install(t, manifest, runner))
    install_rules(names, runner)
    if "grok" in names:
        print(install_grok_config(runner))
    print(retire_pack_skills(runner))
    if args.plugins and disable_plugins(args.dry_run):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
