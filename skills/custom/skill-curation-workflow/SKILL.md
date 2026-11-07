---
name: skill-curation-workflow
description: "Review GitHub skills, fit-check, install to Hermes profiles."
version: 1.0.0
author: Hermes Orchestrator
metadata:
  hermes:
    tags: [skills, curation, installation, profile, github, review, workflow]
    category: hermes
    always_load: false
---

# Skill Curation Workflow

Use when the user provides a GitHub link or skill name and asks you to review it for installation into a Hermes profile.

## When to Use

- User says "here you go" or "what about this one" with a GitHub link
- User asks you to analyze a skill for fit before installing
- User asks you to find sources of Hermes Agent skills (YouTube, GitHub, blogs, communities)
- User says "next skill?" and you're in a multi-skill review loop

## When NOT to Use

- Creating new skills from scratch (use `skill_manage` directly)
- Removing/deleting skills
- Installing dependencies or packages (those are separate tasks)

## Phase 0: Discover Skill Sources

Use when the user asks to **find** Hermes Agent skills, channels, repos, or communities — before any specific link is provided. Cast a wide net across categories:

1. **YouTube** — Search channels that curate/test/round up Hermes skills. Search terms: `"Hermes Agent skills"`, `"Hermes Agent automations"`, `"Hermes Agent tutorial"`, creator names like Dubibubi, Superbash (BoxminingAI), Parker Prompts, Happy Shan. See `references/skill-discovery-sources.md` for known creators.

2. **GitHub** — Search for "awesome" lists and skill collections:
   - `awesome-hermes-agent` — community directories (sorted by stars)
   - `awesome-hermes-skills` — install-ready skill packs
   - `hermes-agent self-evolution` — official optimization framework
   - Individual skill repos: search `topic:hermes-agent` on GitHub

3. **Communities** — Check Nous Research Discord (discord.gg/NousResearch), Hacker News threads, and Reddit (r/LocalLLaMA, r/AIagents) for skill announcements and discussions.

4. **Blogs & Newsletters** — Search Medium, Dev.to, Substack for Hermes Agent walkthroughs and roundups. General AI agent newsletters may cover Hermes skills.

5. **Use the research prompt** — See `references/skill-discovery-sources.md` for a reusable prompt template that covers all categories. Delegate to `deep-researcher` with the prompt when the user asks for broad discovery.

6. **Return findings** — Organize by category (YouTube / GitHub / Community / Blog). Include quality signals (stars, subs, last update). Let the user pick which to explore further.

## Phase 1: Analyze the Skill

1. **Clone the repo** — `git clone --depth 1 <url>` to /tmp/
2. **Read the README** — Understand purpose, supported platforms, install method
3. **Examine the skill directory** — Read SKILL.md, check references/ structure
4. **Check for a Hermes-native variant first** — Before any platform-adaptation analysis, check whether the repo ships a `.hermes/skills/` directory (many multi-platform repos like pbakaus/impeccable ship a ready-to-copy Hermes adaptation). If present, skip steps 4b–4f below: the Hermes variant is already adapted, install it directly from `.hermes/skills/<name>/`. Go straight to Phase 2 for fit assessment.

5. **Assess the upstream invocation model (non-Hermes repos only)** — Skills from OpenAI/Anthropic/Claude-Code-oriented repos (e.g. mattpocock/skills) use conventions that DON'T translate to Hermes:
   - `disable-model-invocation: true` in frontmatter = an OpenAI/Anthropic convention meaning "don't auto-load, only run on explicit command." Hermes ignores this flag and loads by description relevance.
   - An `agents/` subfolder (e.g. `agents/openai.yaml`) is agent-interface metadata for those code agents — Hermes does NOT consume it; don't copy it, and don't treat its absence as a broken install. Copy the vetted SKILL.md only.
   - A SKILL.md whose whole body is `Run a "/<name>" session.` is a **slash-command stub**, not a real skill. In these repos a "pair" pattern is common: a stub wrapper (e.g. `grill-me`) pointing at the substantive skill (e.g. `grilling`). The stub is redundant in Hermes — only the model-invoked sibling delivers value.
   - **Check for an already-adapted copy on the target profile before overwriting.** If the profile already has a richer/adapted version of the skill (e.g. `grill-me` adapted for the orchestrator), confirm with the user whether the authentic stub should replace it or be left alone — default to leaving the richer one untouched.
6. **Determine core domain** — What class of work does this skill enable?

## Phase 2: Profile Fit Assessment

1. **Discover ALL profiles on disk** — Run `ls /home/liam/.hermes/profiles/`. Do NOT rely solely on the orchestrator's routing table in the system prompt — it may be stale or miss profiles that exist on disk (including ones with broken symlinks). Check each path with `file <path>` to catch dead symlinks.

2. **For each candidate, read SOUL.md** — Does the domain match the profile's identity? If the path is a broken symlink, note it separately — the profile may still need the skill once repaired.

3. **Apply the NEED test** — Would the profile use this regularly in core work? Not just "could use" but NEEDS.

4. **Consider the user's actual workflow broadly** — The user operates a K-12 IT environment (AD, Intune, Zabbix, PaperCut, Ansible, PS), but also uses Hermes for broader purposes. When evaluating a skill:
   - Think of concrete K-12 IT scenarios where the skill would be used, even if the domain isn't obvious (security incidents, phishing/voicemail deepfakes, student safety, digital forensics, media authenticity verification).
   - Also consider general use cases beyond K-12 IT (personal projects, other hobbies, research).
   - If you can only think of edge cases rather than regular use, say so honestly — but actually try to think of scenarios first.
   - **When the user pushes back on a "not relevant" dismissal, re-evaluate immediately.** Broaden your scenario search and ask yourself: "What real-world K-12 IT incident response or operational problem could this solve?" Then report your revised analysis.

5. **Check for overlap with existing skills on each candidate profile.** Before recommending installation, explicitly check what skills already exist on the target profile(s):
   - Run `hermes --profile <name> skills list --source local --enabled-only` and inspect the SKILL.md descriptions
   - Cross-reference: does the new skill cover the same domain or workflow as an existing skill? If so, assess whether it is REDUNDANT (same capability, different name) or COMPLEMENTARY (different approach, useful as fallback/alternative)
   - REDUNDANT overlap — flag as skip, explain which existing skill already provides the capability, cite evidence (matching triggers, overlapping descriptions, same tool dependencies)
   - COMPLEMENTARY overlap — note it in the report but do not skip. Explain how they differ (e.g., one is a backend toolset, the other is a workflow methodology; or one is domain-specific, the other is process-generic)
   - When overlap is ambiguous, read both SKILL.md files to resolve, not just the skill name
   - Report findings: "No overlap with existing skills" or "Overlaps with [existing skill] — [redundant/complementary]"

6. **Justify your recommendation** — Explain why each profile does or doesn't need it, with specific references from the skill's content and the profile's SOUL.md. For dismissals, include the scenario you considered and why it still falls short. If overlap was checked, include the overlap verdict.

## Phase 3: Report and Wait for Decision

- Name the skill, what it does
- List which profiles NEED it (with justification)
- Describe workflow improvement
- Wait for user to say "setup" or "setup with [profile]" or "skip"

## Phase 4: Installation

When user says "setup" (defaults to recommended profile) or "setup with [profile]":

1. **Fix broken symlinks** — Check with `file` or `ls -la /home/liam/.hermes/profiles/<profile>/`
2. **Choose install method:**
   - **skills.sh tap**: `hermes skills tap add <owner>/<repo>` then `hermes skills install <name> --category <cat>`
   - **Manual copy**: `cp -r /tmp/<repo>/skills/<dir> /home/liam/.hermes/profiles/<profile>/skills/<category>/`
   - **Cross-agent install (Claude Code, Codex)**: for skills consumed by non-Hermes coding agents, keep a canonical copy in `~/.agents/skills/<name>/` and symlink from each agent's skills dir:
     ```bash
     mkdir -p ~/.agents/skills
     cp -r /tmp/<repo>/skills/<name> ~/.agents/skills/<name>/
     ln -sfn ~/.agents/skills/<name> ~/.claude/skills/<name>
     ln -sfn ~/.agents/skills/<name> ~/.codex/skills/<name>
     ```
     Verify byte-equivalence: `diff ~/.agents/skills/<name>/SKILL.md ~/.claude/skills/<name>/SKILL.md`
   - **Plugin install**: `cp -r /tmp/<repo>/plugins/<plugin> /home/liam/.hermes/profiles/<profile>/plugins/` then `hermes plugins enable <plugin>`
   - **System daemon** (SkillClaw, Agent Reach): pip install in venv, then run setup/start
3. **Verify** — `hermes skills list --source local | grep <name>`
4. **Handle plugins** — `hermes plugins list | grep <name>`, enable if needed

## Phase 5: Ask for Next

- Ask "Next skill?"
- Repeat from Phase 1
- Stop when user says done

## Phase 6: Capture Ideas for New Skills

Use when the user describes a skill they want to build later (not install now), or asks you to "add to my task list" for future work.

1. **Understand the idea** — What would the skill do? What triggers it? What profile would use it? Capture enough context that the user won't have to re-explain later.

2. **Create an Obsidian storage folder (if applicable)** — If the skill produces output files (drafts, reports, notes), create a destination folder in the vault:
   - Pick a name that makes sense for the site/app/system the output is for
   - Place it under the matching PARA area (e.g. `Areas/<folder-name>/`)
   - Create a folder note with frontmatter (title, created date, type, tags) and a dynamic table view showing its contents
   - See `references/obsidian-folder-setup.md` for the folder note template

3. **Add to Google Tasks** — Using the user's personal Google account, add a task to "My Tasks":
   - Title: clear action-oriented title (e.g. "Create Hermes skill: auto-draft blog posts from work activity")
   - Notes: bullet points of the idea in enough detail to be actionable, including the Obsidian folder path if created
   - Do NOT set a due date unless the user specifies one
   - See `references/google-tasks-capture.md` for the API pattern

4. **Report** — Confirm what was captured and where: "Added to Google Tasks / Created folder at Areas/X/"

## Phase 7: Publish Skill to External Repo

Use when the user asks you to add a third-party skill to their external skills collection (e.g. `fhlkfds/ai-skills`) as a pull request — the outbound equivalent of Phase 1→4.

### When to use
- User says "add this skill to my repo", "open a PR for this", or provides a URL and says "put it in the repo"
- User has an existing skills collection repo (check `fhlkfds/ai-skills` first) and wants each skill contributed as its own PR

### Workflow

1. **Fetch the upstream SKILL.md** — Use `web_extract` on the raw GitHub URL for the file. Verify it loaded (not an HTML page or a 404).

2. **Check the target repo's conventions** — Inspect the repo's directory layout. Most skill collections use `skills/<name>/SKILL.md` (one folder per skill, SKILL.md inside). Match whatever the repo already does — do not introduce a new layout.

3. **Confirm fork access** — If `gh auth status` shows your token user is not a collaborator on the upstream repo, the fork path is required:
   - Fork via GitHub web or `gh repo fork`
   - Switch the fork's push URL to SSH if the HTTPS token lacks write: `git remote set-url --push fork git@github.com:<fork-user>/<repo>.git`
   - `gh pr create` uses whichever `gh` account is active; switch with `gh auth switch --user <fork-owner>` if needed, then switch back

4. **Create a topic branch** — From current `main` synced with upstream:
   ```bash
   git checkout main
   git reset --hard upstream/main   # or origin/main if you fetched directly
   git checkout -b add-<skill-name>
   ```

5. **Write the file** — `mkdir -p skills/<skill-name>` then write `skills/<skill-name>/SKILL.md` with the fetched content.

6. **Commit and push to the fork**:
   ```bash
   git add skills/<skill-name>/SKILL.md
   git commit -m "Add <skill-name> skill"
   git push -u origin add-<skill-name>    # or the fork remote
   ```

7. **Open the PR**:
   ```bash
   gh pr create --repo <owner>/<repo> --head <fork-user>:<branch> \
     --title "Add <skill-name> skill" \
     --body "Adds the \`<skill-name>\` skill (from <source>)."
   ```

8. **Verify** — `gh pr view --json state,url` confirms state=OPEN and the URL is valid.

9. **After the PR merges, install locally** — Once the PR is merged (manually if your user lacks push permissions on the upstream repo), install the new skill:
   - If the repo has an install script (e.g. `fhlkfds/ai-skills` has `install.sh`): run it to sync all skills to local agents
   - Otherwise, use Phase 4 (Installation) above for Hermes profile install, or the Cross-agent install method under Manual copy for Claude Code/Codex
   - Verify: `find ~/.agents/skills/<name> -name SKILL.md` and confirm the agent can load it

### User preferences (Liam)

- Each skill gets its own branch and PR. Never batch multiple skills into one PR.
- Frontmatter: name + description only (see `writing-for-agents/references/skill-format-preferences.md`).
- The body of the PR title is "Add <name> skill". Body says where it came from.

### Pitfalls

- `web_extract` on a raw GitHub URL returns the file's plain text wrapped in a description like "Branch: main / Repository: owner/repo" before the `---` frontmatter. Strip that prefix before writing — the SKILL.md starts at the first `---`.
- `gh pr create` requires `--head <fork-user>:<branch>` when the branch is on a fork. Omitting it defaults to the same repo and fails with 422.
- Push to a fork branch may hit HTTPS 403 if the active token lacks write — switch the fork remote to SSH push URL before retrying.
- Do not strip the upstream skill's body content (Trigger/Workflow/Guardrails/Output) even if the user prefers slim format — the upstream author's content is their expression. Only reformat when the user explicitly asks you to trim it.

### skills.sh tap
```bash
hermes skills tap add <owner>/<repo>
hermes skills install <name> --category <category>
# NOTE: install only accepts ONE skill per call, not a list
# NOTE: some taps don't auto-index skills — if install fails, use manual copy
```

### Manual copy (most reliable)
```bash
cp -r /tmp/<repo>/skills/<skill-dir> /home/liam/.hermes/profiles/<profile>/skills/<category>/
```
When copying from OpenAI/Anthropic-oriented repos, drop `agents/openai.yaml`, ignore `disable-model-invocation`, and copy ALL root-level companion files the SKILL.md links via relative paths (e.g. `teach` needs its four `*-FORMAT.md` files). Install-confirmation & desktop-trigger details: `references/openai-oriented-skill-repos.md`.

### Plugin installation
```bash
cp -r /tmp/<repo>/plugins/<plugin> /home/liam/.hermes/profiles/<profile>/plugins/
hermes plugins enable <plugin>
# Takes effect on next session
```

### Cross-profile CLI coding-agent wiring (Claude Code etc.)
When the target is a coding-agent profile whose home is sandboxed, a CLI binary
+ auth must be wired into the profile's own home — the skill alone is not
enough. See `references/cross-profile-cli-coding-agent-wiring.md` for the
verified symlink recipe (bin -> real user path, shared `.claude.json` +
`.claude` auth), the "skill presence ≠ usable tool" check for existing installs,
and the scope-first guidance (which profiles / where design skills go). Also
covers when a profile like argus stays Codex-primary while gaining `claude`.

### System daemon install (SkillClaw, Agent Reach, etc.)
These are not standard skills — they run as background services that integrate with Hermes at the proxy/config level. See `references/third-party-system-install.md` for full verified patterns including:
- PEP 668 venv workarounds
- npm corepack shims + local prefix (no sudo)
- config rewrite verification
- doctor/health check patterns

## User Interaction Patterns

- User answers with concise commands: "do it", "setup", "then do it", "yes"
- "setup" = use the profile you recommended
- "setup with [profile]" = use this specific profile
- "do it" / "yes" when asked to choose between options = install on ALL recommended profiles, don't ask again
- "do it" / "yes" when only ONE profile was recommended (no choice given) = install on that single profile
- "do it for [profile] only" / "do to [profile] only" = install on that specific profile only, even if you recommended multiple
- "skip" / "next" = move on
- Always ask "Next skill?" after installation
- Provide thorough justification when user pushes back on recommendations
- **When the user says "do it" after you asked a clarifying question, treat it as approval for the most expansive option you proposed** — they want action, not more questions

## Verification

After installation:
- `hermes skills list --source local | grep <name>`
- `hermes plugins list | grep <name>` (if applicable)
- Check the skill is listed as "enabled"
- Test any required dependencies

## Pitfalls

- Broken symlinks in `/home/liam/.hermes/profiles/` — always check before installing
- PEP 668 system Python may need venv for pip-based installs
- `hermes skills install` only accepts ONE skill per call, not a list
- Some taps don't auto-index skills — may need manual copy fallback
- Plugin installs take effect on next session, not immediately
- SkillClaw setup is interactive — use `skillclaw config <key> <value>` for non-interactive config
- **Obsidian folder creation** — when a skill produces output files (drafts, reports, notes), create an Obsidian folder + folder note as part of setup. See `references/obsidian-folder-setup.md` for the pattern.
- **Google Tasks for ideas** — when the user describes a skill they want to build later, capture it as a Google Tasks task. See `references/google-tasks-capture.md` for the API pattern.
- **Repo-root companion scripts may not ship inside the skill dir** — skills pulled from a *profile-template / distribution* repo (e.g. `codegraphtheory/hermes-profile-template` → `skills/prompt-engineering`) often reference generator/validator scripts and templates that live at the REPO ROOT, not inside the skill folder (e.g. `scripts/generate_profile.py`, `scripts/validate_profile.py`, `templates/profile.params.yaml`). A bare skill-folder install will NOT run those steps. After installing, grep the installed SKILL.md for relative `scripts/`/`templates/` paths and check whether they resolve inside the skill dir; if they point at repo-root assets, flag it to the user and offer (a) keep as pure methodology, (b) pull the referenced assets into the skill's `templates/`/`scripts/` subfolders to make it self-contained, or (c) install the full upstream template repo. Default to (a) when the referenced generator is another role's job — e.g. profile-DISTRIBUTION generation is hephaestus/hermes-profile-engineering's domain, not the prompt-engineer role's. This differs from OpenAI-repo companion files (`*-FORMAT.md`) which live beside the SKILL.md; these root-scripts live several levels up.
- **Specialist roles may have no standalone profile dir** — routing roles like prompt-engineer, deep-researcher, code-reviewer, backend-developer are not always separate on-disk Hermes profiles; they can be routing targets that run inside the orchestrator profile (confirmed on Liam's box: real profile dirs are `anvil, argus, forge, hephaestus, oracle, orchestrator, scribe, vista, wiki-researcher`, and every prompt-authoring skill — `coding-agent-prompt-authoring`, `hermes-profile-engineering`, `grilling` — lives under the orchestrator's `skills/`). When the user says install a role-skill "for the profile that will use it most," first `ls /home/liam/.hermes/profiles/` (per Phase 2) to confirm that role actually has its own profile dir; if it doesn't, install into the orchestrator profile's skills dir and state the role runs there. Never invent a profile path that doesn't exist on disk.

## Skill Library Optimization (Internal Audit)

Use when the user wants to reduce the profile's skill index overhead by auditing existing skills, not importing new ones. The index (every skill name + description) is injected every turn and costs tokens — this workflow trims it systematically.

### 1. Inventory

Enumerate every SKILL.md, parse its YAML frontmatter, and measure the injected description length (the real index cost, not the full file size):

```python
import glob, re, yaml

for f in sorted(glob.glob('/home/liam/.hermes/profiles/<profile>/skills/**/SKILL.md', recursive=True)):
    t = open(f).read()
    m = re.match(r'^---\n(.*?)\n---', t, re.S)
    if not m: continue
    fm = yaml.safe_load(m.group(1)) or {}
    name = str(fm.get('name', f.split('skills/')[1]))
    desc = ' '.join(str(fm.get('description','') or '').split())
    cost = len(name) + len(desc)
    print(f'{cost:>5}  {f.split("skills/")[1]}')
```

Total at the bottom gives the true per-turn index char cost (divide by ~4 for tokens).

### 2. Classify

Sort into three tiers. Group by category; one-line reason per skill:

- **KEEP** — standing job domains, Hermes ops, active pipelines, daily surface tools. No explanation needed beyond the category name.
- **CUT** (recommended) — novelty/modes, dead one-off installs, skills duplicated by specialist profiles (SOUL says delegate execution), no usage in user memory or history.
- **YOUR CALL** — borderline: used occasionally but can reload when needed, or overlaps with a specialist but was deliberately kept.

### 3. Archive (not delete)

Move CUT-tier skill dirs to an archive dir in the same profile directory. Reversible with a single `mv` back — no data loss:

```bash
SKILLS=/home/liam/.hermes/profiles/<profile>/skills
ARCHIVE=/home/liam/.hermes/profiles/<profile>/archive/skills-trim-$(date +%Y%m%d)
mkdir -p $ARCHIVE
mv $SKILLS/<category>/<skill> $ARCHIVE/<category>/
```

Whole categories (e.g. loopy, omh, teach) move in one `mv $SKILLS/<cat> $ARCHIVE/`.

### 4. Verify

```bash
# Raw file count (includes hidden-dir copies that aren't in index)
find $SKILLS -name SKILL.md | wc -l

# Re-run the YAML parse script to get real index size
```

Report: index chars → token savings, skill count reduction. Changes take effect on the next new session/chat, not the current one.

### Pitfalls

- **Hidden dirs inflate `find` counts** — `.archive`, `.curator_backups`, `.hub` under `skills/` contain SKILL.md copies from backup/curation. They aren't injected into the prompt index but show up in `find **/SKILL.md`. Compare YAML-parsed count vs raw find count to distinguish.
- **Frontmatter parsing needs `re.S`** — use `re.match(r'^---\n(.*?)\n---', t, re.S)` + `yaml.safe_load()`. Multiline YAML descriptions are common; the dotall flag (`re.S`) is essential.
- **Rollback is trivial** — `mv` the dir back from archive. Archiving inside the profile dir keeps the move on the same filesystem (instant, no cross-device error).
- **Index refresh is per-session** — existing sessions still carry the old index. Only new sessions benefit.
- **Descriptions-only, not body** — the injected index contains only `name` + `description` from frontmatter, not the full SKILL.md body. A 100KB skill body costs zero index tokens until loaded; a 100-char description costs 100 chars every turn. Measure what you actually save.
- **Archived skills can be reloaded** — nothing prevents reloading a needed skill from archive. This is not a delete, just a trim.