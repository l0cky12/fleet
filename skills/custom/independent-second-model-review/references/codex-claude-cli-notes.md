# Codex and Claude Code CLI notes (verified on this host)

Session-verified details for driving coding-agent/model CLIs headless.

## Claude Code (independent review)

Binary: `~/.local/bin/claude` (2.1.225). Creds under `~/.claude.json` and `~/.claude/`.

Working review invocation (exit 0, model `claude-opus-4-8` accepted on first try):
```
export HOME=/home/liam
cd <repo>
claude -p --model claude-opus-4-8 --output-format text --permission-mode bypassPermissions "<review prompt>"
```

- `-p/--print` = headless, print response and exit.
- `--model <slug>` accepts an alias ('opus'/'sonnet') or full name ('claude-opus-4-8'). The tooltip reads "Provide an alias for the latest model (e.g. 'fable', 'opus', or 'sonnet') or a model's full name."
- A startup warning reliably names the current available model when the default is down: e.g. "Claude Fable 5 is currently unavailable. Please use Opus 4.8 or another available model." Use that to discover a valid slug.
- `--permission-mode bypassPermissions` avoids interactive permission prompts, but MUST be paired with a strict "read-only, do not modify any files" instruction.
- `--output-format text` gives clean stdout to capture verbatim.

Use `--model <slug>` rejection handling: if a specific slug is rejected, fall back to the alias 'opus'.

## Codex (implementation / agent)

Binary: `~/.local/bin/codex` (0.146.1). Auth/config under `~/.codex/`.

Working implementation invocation (exit 0, sandbox danger-full-access):
```
export CODEX_HOME=/home/liam/.codex
codex exec --skip-git-repo-check --sandbox danger-full-access -C <dir> "<prompt>"
```

### `--max-turns` is NOT a flag in codex 0.146.x
`codex exec --max-turns 80` fails with:
```
error: unexpected argument '--max-turns' found
```
Turn budget is a **config** value, not a CLI arg. Use:
```
codex exec ... -c model_max_turns=80 "<prompt>"
```
or resume an interrupted run with `codex exec resume --last`.

### CODEX_HOME is required in sandboxed Hermes shells
`export CODEX_HOME=/home/liam/.codex` before invoking codex — the sandboxed HOME otherwise breaks codex auth.

### Sandbox type controls file-write capability

`--sandbox <type>` is not optional when the prompt expects file output:

| Sandbox type | Writes allowed | U/Pse for |
|---|---|---|
| `danger-full-access` | ALL | Implementation, full write access |
| `workspace-write` | Only within `-C <dir>` | Worktree builds, scoped changes |
| `read-only` | NONE — stdout only | Audits, reviews, research |

**Read-only sandbox blocks ALL writes including `/tmp/`.**
If the prompt says "Save the report to /tmp/out.md", codex will silently fail to write it and the deliverable only exists in stdout. The orchestrator must extract it from the codex log, not from a file path. Audit/review prompts MUST request stdout delivery ("Print the complete report in your final message"), not file output.

## Lessons from the review runs

- Capturing the **verbatim** model output (not a subagent paraphrase) is the deliverable; the exit code and `git status --short <dir>` afterward are the provenance checks.
- A second model returned "OVERALL: PASS WITH CAVEATS" with a real medium defect (Licensing API `customerId='my_customer'` misuse — the Directory API accepts the alias, the License Manager API typically wants the real customer id or primary domain). Treat caveats as actionable, and confirm them against official docs / working community code rather than relaying uncritically.
- Redundant parallel implementer/review runs on the same directory race and clobber each other. If a late duplicate arrives, kill its process and re-verify the surviving, committed state before reporting done.