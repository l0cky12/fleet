# wiki-researcher Profile Build (2026-07-23)

## Architecture

Three-skill split for knowledge-base access:

| Skill | Purpose | Write access |
|---|---|---|
| `wiki-search` | Read-only retrieval, follow links, cite exact filenames | Never |
| `wiki-update` | Create/edit wiki pages | Only after explicit approval |
| `wiki-ingest` | Convert external content (docs, videos, articles) into structured pages | Only after approval |

## Key Design Decisions

- **Read/write separation** prevents search from accidentally modifying the knowledge base. wiki-search has no write intent — it's a hard boundary.
- **wiki-ingest as third skill** keeps conversion logic separate from pure create/edit. Ingest includes source-fetching and categorization; update just writes.
- **wiki-search uses web fallback after wiki miss** — not before. Returns "Not found in wiki" clearly, then optionally searches web.
- **Exact filename citations** every answer must trace to a file under the wiki root.

## Wiki Directory Structure

```
/home/liam/Resource/AI-Wiki/
├── index.md            # Landing page with section links
├── infrastructure/     # Network, servers, hardware
├── papercut/           # Print management
├── active-directory/   # AD, Group Policy, Entra ID
├── linux/              # Linux administration
├── projects/           # Per-project notes
├── sources/            # Reference links
└── inbox/              # Uncategorized / drafts
```

## Hermes Config (minimum viable)

```yaml
model:
  default: deepseek/deepseek-v4-flash
  provider: openrouter
agent:
  max_turns: 50
approvals:
  mode: manual
platform_toolsets:
  cli:
    - web
    - file
    - skills
    - clarify
    - terminal
    - memory
    - session_search
skills:
  allowed_dirs:
    - wiki-search
    - wiki-update
    - wiki-ingest
```

## Toolset Philosophy

- `web` — only for web fallback when wiki lacks an answer (not for general browsing)
- `skills` — loads the three wiki skills on demand
- `clarify` — ask user when search terms are ambiguous
- `terminal` — only for listing directories / quick file operations
- `session_search` — recall past wiki discussions
- `memory` — cross-session preferences
- **No** `browser`, `code_execution`, `vision`, `image_gen`, `tts`, `delegation`, `cronjob`, `computer_use`

## Orchestrator Routing

Add to orchestrator's SOUL.md:

```
## Knowledge-Wiki Routing

Delegate to wiki-researcher when:
- Searching the personal knowledge wiki
- Retrieving previous technical notes or procedures
- Comparing information across wiki pages
- Finding procedures documented in the vault
- Creating, editing, or reorganizing wiki pages
- Converting external knowledge into wiki pages

**Do not** search or modify the wiki directly — always route through wiki-researcher.
```

## Techniques Verified

1. **`skills.allowed_dirs`** in config.yaml is the cleanest way to prune bundled skills. List only the directories under `<profile>/skills/` that should be visible. All others are ignored at runtime. Verified with `hermes -p <name> skills list --source local --enabled-only`.
2. **Creating profile without `--no-skills` then pruning** is fine — `allowed_dirs` makes the bundling irrelevant. `--no-skills` is cleaner but `allowed_dirs` works as a post-hoc fix.
3. **API key per profile**: copy `OPENROUTER_API_KEY` (or the relevant key) from `~/.hermes/.env` to the profile's `.env` with `grep OPENROUTER_API_KEY ~/.hermes/.env >> ~/.hermes/profiles/<name>/.env`.
4. **Smoke test**: `hermes -p <name> chat -Q -q "<question>"` — must return a real answer, not just "no API key".
5. **Config migration**: Always run `hermes config migrate --profile <name>` after writing config.yaml for a new profile to bring `_config_version` current.
6. **Cross-profile writes**: When writing skills/config to a profile from the orchestrator session, use `cross_profile=True` on write_file/patch. The guard is defense-in-depth, not a hard boundary — terminal can bypass.