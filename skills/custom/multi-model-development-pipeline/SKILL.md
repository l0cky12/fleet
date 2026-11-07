---
name: multi-model-development-pipeline
description: "Route Claude spec/Codex impl/Grok script via pstack skills."
---

# Multi-Model Development Pipeline

Configure a development pipeline where different AI models take on specialized roles — Claude for spec/architecture/adversarial review, Codex for test-first implementation, Grok for boilerplate and standalone scripts — using pstack as the shared skill foundation.

## Prerequisites

- **pstack skills installed**: `npx skills add backnotprop/pstack`
- **Claude Code CLI** available (`claude` on PATH)
- **Codex CLI** available (`codex` on PATH, or via `CODEX_HOME`)
- **Grok CLI** available via `llm -m grok-beta` or OpenAI-compatible API client
- **Git repository** with a configured `AGENTS.md` or `CLAUDE.md`

## Model Routing Configuration

### Claude Code pstack Model Config

Create `~/.claude/rules/pstack-models.md`:

```markdown
# pstack Models (Claude Code)

| Role | Model |
|---|---|
| Code roles: feature/refactoring, bug-fix, perf-issue, hillclimb | `claude-sonnet-5-5` |
| Explorers, investigators, tooling, swarm workers | `claude-sonnet-5-5` |
| Judgment and prose, hardest tasks, explainer, synthesizers | `claude-opus-5-5` |
| Panels: arena runners, architect runners, interrogate reviewers | `claude-opus-5-5` + `claude-fable-5-1` |
| Arena cross-judge pool (tried in order) | `claude-opus-5-5`, `claude-fable-5-1` |
```

Run this after installation (`/poteto-mode` generates it). Claude Code reads it on new session start.

### Codex pstack Model Config

Create `~/.agents/pstack-models.md` — Claude model names do NOT work for Codex. Use this template:

```markdown
# pstack Models (Codex)

| Role | Model | Reasoning Effort |
|---|---|---|
| Code roles: feature, bug-fix, refactoring | `o3` | high |
| Explorers, tooling, swarm workers | `o3-mini` | medium |
| Judgment, architect, synthesizers | `o3` | high |
| Fast implementation / scratchpad | `gpt-4.1` | none |
```

Run `/setup-pstack` inside Codex to generate this interactively.

## AGENTS.md Multi-Agent Routing

At the repo root, configure agent routing in `AGENTS.md` (or `CLAUDE.md`):

```markdown
## Agent Delegation Matrix

| Agent | Primary Role | Core Skills | Constraints |
| :--- | :--- | :--- | :--- |
| **Claude** | Specs, Architecture, Review | `to-spec`, `to-tickets`, `code-review`, `interrogate` | Does not implement large diffs directly |
| **Codex** | Implementation, Bug Fixes | `tdd`, `implement`, `figure-it-out` | Never reviews own PRs; requires test output |
| **Grok** | Boilerplate, Research, Scripts | `research`, `bro`, standalone scripts | No autonomous multi-file refactoring |

### Workflow Pipeline
1. **Spec & Review (Claude)**: `/poteto-mode` or `/architect` for design; `/code-review` or `/interrogate` for adversarial review.
2. **Implement (Codex)**: `/tdd` for test-first; `/figure-it-out` for remediation.
3. **Scaffolding (Grok)**: `llm -m grok-beta` for self-contained scripts, docs lookups, and research.

### GitHub Routing Labels
- `agent:claude` — issue assigned to Claude (planning/architecture)
- `agent:codex` — issue assigned to Codex (implementation)
- `needs-review` — implementation ready for adversarial review
```

## Execution Flow

### Manual Step-by-Step

```bash
# 1. Design & Spec with Claude
claude -p "/architect <description>" > docs/spec.md

# 2. Boilerplate with Grok (optional)
llm -m grok-beta "Draft implementation for: $(cat docs/spec.md)" > src/draft.ts

# 3. Test-First Implementation with Codex
codex exec --sandbox danger-full-access "/tdd Implement based on docs/spec.md"

# 4. Adversarial Review with Claude
claude -p "/interrogate Review the uncommitted diff"
```

### Automated Pipeline Script

Save as `scripts/auto-code.sh` in the repo root:

```bash
#!/usr/bin/env bash
set -euo pipefail

TASK="${1:?Usage: $0 "Task description"}"

cd "$(git rev-parse --show-toplevel)"
BRANCH="auto/$(echo "$TASK" | tr '[:upper:]' '[:lower:]' | tr -cs '[:alnum:]' '-' | sed 's/-*$//')"
git checkout -b "$BRANCH" main

echo "==> 1. Spec with Claude..."
claude -p "/architect $TASK" > .scratch/spec.md

echo "==> 2. Grok boilerplate..."
llm -m grok-beta "Draft implementation scaffolding for: $(cat .scratch/spec.md)" > .scratch/draft.ts

echo "==> 3. Codex TDD..."
codex exec --sandbox danger-full-access "/tdd Implement .scratch/spec.md using .scratch/draft.ts"

echo "==> 4. Claude review..."
claude -p "/interrogate Review the uncommitted diff against .scratch/spec.md"
```

### Batch Issue Resolver

Process all open GitHub issues sequentially through the pipeline:

```bash
#!/usr/bin/env bash
set -euo pipefail

REPO="${1:?Usage: $0 owner/repo}"

for id in $(gh issue list -R "$REPO" --state open --json number --jq '.[].number'); do
  echo "==> Issue #$id"
  gh issue view "$id" -R "$REPO" --json number,title,body > ".scratch/issue-$id.json"
  ./scripts/auto-code.sh "Fix issue #$id"
  gh pr create -R "$REPO" --title "fix(#$id): $(jq -r .title < .scratch/issue-$id.json)"
  sleep 30  # rate limit
done
```

## Pitfalls

- **Never let the same model review its own PR.** Codex implements; Claude reviews. Cross-model adversarial review catches type leaks, boundary regressions, and missed edge cases that self-review misses.
- **Claude Code and Codex use separate model config files.** `~/.claude/rules/pstack-models.md` is for Claude; `~/.agents/pstack-models.md` is for Codex. Claude model names (`claude-*`) do NOT work in Codex — it expects OpenAI-compatible names (`o3`, `gpt-4.1`).
- **pstack standalone mirror is NOT `setup-matt-pocock-skills`.** `backnotprop/pstack` is a standalone mirror of pstack skills. Matt Pocock's skills are a separate repo at the cursor/plugins upstream. When a user asks about a specific GitHub link, read that repo FIRST before loading an installed skill with a similar name.
- **pstack skills have dependency groups.** Some skills work standalone (`unslop`, `bro`, `tdd`); others require siblings (`architect` needs `arena` + `how`; `poteto-mode` needs all `principle-*` skills). Install the dependency set, not individual picks in isolation. See the README's Dependency table.
- **Reasoning effort is agent-specific.** Codex uses a `model_reasoning_effort` flag set per execution; Claude Code routes effort by model tier. Don't assume the same effort setting transfers between agents.
- **Restart after pstack model config changes.** Claude Code loads `~/.claude/rules/pstack-models.md` only at session start. Edit then restart the agent — the new model routing won't apply mid-session.

## References

### Related Skills

- `setup-matt-pocock-skills` — Scaffolds Matt Pocock's engineering workflow (repo-level issue tracker, triage labels, domain docs). Run that once per repo before using these pipeline skills.
- `claude-code` — Delegate to Claude Code CLI
- `codex` — Delegate to Codex CLI
- `t3-code` — Drive coding agent threads on T3 Code server
- `coding-agent-alt-model-routing` — Run Codex with alternate model