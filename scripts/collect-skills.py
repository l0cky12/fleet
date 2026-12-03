#!/usr/bin/env python3
"""Harvest skills from this machine's agent configs into skills/.

Run on the machine that holds the originals (hermes). Rewrites skills/custom,
skills/vendor, skills/manifest.json and skills/README.md from scratch, so it is
safe to rerun after you add or edit a skill anywhere.
"""
import glob
import json
import os
import re
import shutil
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

HOME = Path.home()
REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "skills"

SECRET_PATTERNS = [
    re.compile(p)
    for p in (
        r"(?<![A-Za-z0-9])sk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}",
        r"gh[pousr]_[A-Za-z0-9]{30,}",
        r"github_pat_[A-Za-z0-9_]{30,}",
        r"xox[abprs]-[A-Za-z0-9-]{10,}",
        r"AKIA[0-9A-Z]{16}",
        r"tskey-[A-Za-z0-9-]{10,}",
        r"AIza[0-9A-Za-z_-]{35}",
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        r"(?i)\b(?:password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['\"][^'\"\s<>{}$]{8,}['\"]",
    )
]
PLACEHOLDER = re.compile(r"(?i)secret\d*['\"]|example|changeme|your[_-]|xxxx|redacted|<|['\"]/")
SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "venv"}
LEFT_OUT_PREFIX = "wazuh"


@dataclass
class Skill:
    name: str
    kind: str  # "custom" | "vendor"
    pack: str
    category: str
    description: str
    path: str  # relative to skills/


def frontmatter(skill_md: Path) -> dict:
    text = skill_md.read_text(errors="ignore")
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    fm = {"locky_port": "\n<!-- Adapted from pstack-claude/" in text}
    if m:
        for key in ("name", "description"):
            hit = re.search(rf"^{key}:\s*(.+)$", m.group(1), re.M)
            if hit:
                fm[key] = hit.group(1).strip().strip("'\"")
    return fm


def skill_dirs(root: Path):
    """Outermost directories under root that contain a SKILL.md."""
    found = []
    for md in sorted(root.rglob("SKILL.md")):
        rel = md.relative_to(root).parts
        if any(p.startswith(".") or p in SKIP_DIRS for p in rel):
            continue
        d = md.parent
        if not any(d != f and f in d.parents for f in found):
            found.append(d)
    return found


def names_under(*roots) -> set:
    out = set()
    for r in roots:
        for d in skill_dirs(Path(r)) if Path(r).exists() else []:
            out.add(frontmatter(d / "SKILL.md").get("name", d.name))
    return out


def copy_tree(src: Path, dst: Path):
    shutil.copytree(
        src, dst, symlinks=False,
        ignore=shutil.ignore_patterns(*SKIP_DIRS, "*.pyc", ".DS_Store"),
    )


def secret_hits(root: Path):
    hits = []
    for f in root.rglob("*"):
        if not f.is_file() or f.stat().st_size > 2_000_000:
            continue
        try:
            text = f.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        for pat in SECRET_PATTERNS:
            for m in pat.finditer(text):
                if PLACEHOLDER.search(m.group(0)):
                    continue
                hits.append(f"{f.relative_to(root)}: {m.group(0)[:12]}…")
    return hits


def newest(pattern: str) -> Path:
    matches = sorted(glob.glob(str(HOME / pattern)))
    if not matches:
        sys.exit(f"missing source: ~/{pattern}")
    return Path(matches[-1])


def main():
    pstack = newest(".claude/plugins/cache/pstack-claude/pstack/*")
    mattpocock = newest(".claude/plugins/cache/claude-plugins-official/mattpocock-skills/*")
    claude_ai = newest(".claude/skills/synced/*")
    hermes = HOME / ".hermes/skills"
    ai_skills = Path(os.environ.get("AI_SKILLS_DIR", HOME / ".local/share/ai-skills")) / "skills"
    if not ai_skills.is_dir():
        sys.exit(f"missing source: {ai_skills}")

    for sub in ("custom", "vendor"):
        shutil.rmtree(OUT / sub, ignore_errors=True)
        (OUT / sub).mkdir(parents=True)

    skills: list[Skill] = []
    quarantined: dict[str, list] = {}

    def add_vendor_pack(pack: str, src: Path, version: str):
        dst = OUT / "vendor" / pack
        copy_tree(src, dst)
        (dst / "VENDORED_FROM").write_text(f"{src}\nversion: {version}\n")
        for d in skill_dirs(dst):
            fm = frontmatter(d / "SKILL.md")
            skills.append(Skill(
                name=fm.get("name", d.name), kind="vendor", pack=pack,
                category="" if d == dst else d.parent.relative_to(dst).as_posix().removeprefix("."),
                description=fm.get("description", ""),
                path=d.relative_to(OUT).as_posix(),
            ))

    add_vendor_pack("pstack", pstack, pstack.name)
    add_vendor_pack("mattpocock-skills", mattpocock, mattpocock.name)
    add_vendor_pack("council", HOME / ".claude/skills/council", "Theo Browne, MIT")

    third_party = names_under(pstack, mattpocock, HOME / ".claude/skills/council")

    codex_loose = OUT / "vendor" / "codex-loose"
    for d in skill_dirs(HOME / ".codex/skills"):
        fm = frontmatter(d / "SKILL.md")
        name = fm.get("name", d.name)
        if (fm["locky_port"] or name.startswith(LEFT_OUT_PREFIX)
                or name in third_party or name in {s.name for s in skills}):
            continue
        copy_tree(d, codex_loose / d.name)
        skills.append(Skill(name, "vendor", "codex-loose", "", fm.get("description", ""),
                            f"vendor/codex-loose/{d.name}"))

    manifest = json.loads((claude_ai / "manifest.json").read_text())
    user_made = {s["name"] for s in manifest["skills"] if s.get("creatorType") == "user"}
    candidates = [(d, "claude.ai") for d in skill_dirs(claude_ai) if d.name in user_made]

    hermes_bundled = {
        line.split(":", 1)[0] for line in (hermes / ".bundled_manifest").read_text().splitlines() if line
    }
    hermes_hub = set(json.loads((hermes / ".hub/lock.json").read_text()).get("installed", {}))
    hermes_not_mine = hermes_bundled | hermes_hub | third_party | names_under(
        HOME / ".hermes/hermes-agent/skills", HOME / ".hermes/hermes-agent/optional-skills"
    )
    for d in skill_dirs(hermes):
        if frontmatter(d / "SKILL.md").get("name", d.name) not in hermes_not_mine:
            candidates.append((d, "hermes"))

    vendored = third_party | {s.name for s in skills}
    for d in skill_dirs(ai_skills):
        if frontmatter(d / "SKILL.md").get("name", d.name) not in vendored:
            candidates.append((d, "ai-skills"))

    seen = {}
    for d, origin in candidates:
        fm = frontmatter(d / "SKILL.md")
        name = fm.get("name", d.name)
        if fm["locky_port"] or name.startswith(LEFT_OUT_PREFIX):
            continue
        if name in seen:
            sys.exit(f"name collision: {name} in {seen[name]} and {d}")
        seen[name] = d
        hits = secret_hits(d)
        if hits:
            quarantined[name] = hits
            continue
        copy_tree(d, OUT / "custom" / name)
        category = d.parent.relative_to(hermes).as_posix() if origin == "hermes" else origin
        skills.append(Skill(name, "custom", origin, "" if category == "." else category,
                            fm.get("description", ""), f"custom/{name}"))

    skills.sort(key=lambda s: (s.kind, s.pack, s.category, s.name))
    (OUT / "manifest.json").write_text(json.dumps([asdict(s) for s in skills], indent=2) + "\n")
    write_catalog(skills, quarantined)

    print(f"{sum(s.kind == 'custom' for s in skills)} custom, {sum(s.kind == 'vendor' for s in skills)} vendor skills")
    for name, hits in quarantined.items():
        print(f"QUARANTINED {name}: {len(hits)} possible secret(s), e.g. {hits[0]}")


def write_catalog(skills, quarantined):
    def short(desc):
        desc = desc.replace("|", "\\|")
        return desc if len(desc) <= 140 else desc[:137] + "..."

    lines = [
        "# Skills catalog",
        "",
        "Generated by `scripts/collect-skills.py`. Do not edit by hand; edit the skill and rerun.",
        "",
        "- `custom/` holds skills you wrote: claude.ai custom skills, the skills your Hermes agent built, and your ai-skills repo.",
        "- `vendor/` holds pinned snapshots of third-party packs (pstack, Matt Pocock, council, and a few loose Codex skills).",
        "- [Locky](locky/README.md) is Fleet's opt-in pstack fork and has its own [catalog](locky/locky-skills.html).",
        "- `manifest.json` is the machine-readable list that `scripts/install-skills.py` reads.",
        "",
    ]
    if quarantined:
        lines += ["## Left out (possible secrets)", ""]
        lines += [f"- `{n}`: {len(h)} match(es). Remove the secret, then rerun the collector." for n, h in quarantined.items()]
        lines.append("")
    for kind, title in (("custom", "Custom skills"), ("vendor", "Vendor skills")):
        group = [s for s in skills if s.kind == kind]
        lines += [f"## {title} ({len(group)})", "", "| Skill | Source | Category | What it does |", "|---|---|---|---|"]
        lines += [f"| [`{s.name}`]({s.path}/SKILL.md) | {s.pack} | {s.category or ''} | {short(s.description)} |" for s in group]
        lines.append("")
    (OUT / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
