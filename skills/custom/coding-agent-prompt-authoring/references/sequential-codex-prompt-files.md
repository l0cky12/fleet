# Sequential Codex prompt files: shared preamble + per-feature files

Pattern for multi-feature sequential Codex builds where each feature needs the same
repo ground rules but a different objective. Splits the prompt into numbered files,
concatenated at runtime — avoids duplicating the shared context N times and keeps
each feature's instructions self-contained.

## File structure

```
repo/.codex-prompts/
├── prompt0-shared.md          # Shared preamble — repo ground rules, toolchain, git workflow
├── prompt1-<feature-name>.md  # Feature 1: objective + acceptance + behavior
├── prompt2-<feature-name>.md  # Feature 2
└── prompt3-<feature-name>.md  # Feature 3
```

## What goes in each file

**prompt0-shared.md** — the "always true" context:
- Repository path, remote URLs
- Non-negotiable rules verbatim from the repo's AGENTS.md or conventions file
  (edit source paths, never the live install target; no reload/restart; test requirements;
  git workflow rules; branch naming convention)
- Toolchain invocation (which model, what flags, which sandbox mode)
- Validation gates that apply to every feature (syntax checks, test suite runner,
  commit format, PR creation command)
- DOI NOT include the feature objective or acceptance criteria — that lives in per-feature files.

**promptN-feature.md** — self-contained per feature:
- One objective statement ("Extend X so that when Y happens, Z occurs")
- Required behavior (numbered, measurable)
- File paths to create/modify
- Acceptance criteria specific to this feature
- Must work when concatenated directly after prompt0-shared.md — no preamble, no
  re-introducing the repo.

## Execution

```bash
# Concatenate at runtime — don't merge files on disk
cat .codex-prompts/prompt0-shared.md .codex-prompts/prompt1-feature.md \
  > /tmp/run1.md

# Pipe the combined prompt into the coding agent
codex exec --skip-git-repo-check -C /path/to/repo \
  "$(cat /tmp/run1.md)"
```

## Why this pattern, not one monolithic prompt per feature

- **Shared context changes rarely.** When the repo's AGENTS.md gains a new rule,
  editing one prompt0 file fixes every future feature run — no need to diff-replace
  N prompts.
- **Each feature is grep-able.** `promptN-<name>.md` is findable by feature name;
  a monolithic prompt for each feature requires reading the whole file to know what
  it covers.
- **The orchestrator can loop.** Iterate `for N in 1..$MAX; cat prompt0 promptN > runN; exec`
  — no manual concatenation per feature.
- **Per-feature files double as specs.** A `promptN-feature.md` file is the spec for
  that feature; prompt0 is the universal back-cover.

## What to avoid

- **Don't commit prompt files to the repo unless the user asks.** They're orchestrator
  artifacts, not code. Use a `.codex-prompts/` directory and clean it up (`rm -rf`)
  when the pipeline finishes.
- **Don't fossilize prompt0.** Re-read the repo's AGENTS.md at the START of each
  session, not from last session's prompt0. Repo conventions change.
- **Don't hardcode model/provider in prompt0** when the user may switch between
  native OpenAI auth (`~/.codex/auth.json`) and OpenRouter-backed variants. State the
  default and flag when to override.
- **Don't number gaps.** If you skip from prompt1 to prompt3 without a prompt2, the
  loop breaks. Number consecutively; skip numbers only by having the orchestrator
  count existing files.

## Relationship to other patterns in this skill

- **`codex-exec-implement-from-spec.md`** covers the Codex invocation shape and the
  SIGTERM/143 pitfall — use together when running the exec loop.
- **`scaffold-project-with-coding-agent.md`** covers single-shot Codex project builds;
  this pattern is for **multi-step sequential** builds where each step produces a
  separate PR.
