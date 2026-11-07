---
name: new-coding-project
description: Use when starting a new coding project. Repo+AGENTS.md.
---

# New Coding Project Bootstrap

Pipeline:

1. **Name**: derive a practical kebab-case name from the project description (e.g. "spotify music tracking app" → `spotify-tracker`). Confirm with the user if ambiguous.
2. **Folder**: create `/home/liam/Projects/<name>/`.
3. **GitHub repo**: `gh repo create <name> --private`, then `git init`, `git remote add origin git@github.com:l0cky12/<name>.git`, initial commit (README with one-liner), push to main.
4. **AGENTS.md (BEFORE ANY CODE)**: deep-researched — project purpose, goals/non-goals, tech stack with rationale, architecture, data model, key APIs/integrations (verify current docs/versions via web research), constraints, conventions, build/test commands. This is the contract for all future coding agents in the repo.
5. **Commit and push** AGENTS.md before any implementation work.

Rules:
- No application code during bootstrap — AGENTS.md only.
- Repo always private. GitHub user: l0cky12. Projects live in /home/liam/Projects/.
- If repo name already exists on GitHub, ask before touching it.
