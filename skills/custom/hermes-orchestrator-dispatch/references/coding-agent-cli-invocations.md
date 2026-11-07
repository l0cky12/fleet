# Coding-agent CLI invocation quirks (verified 2026-08)

Durable, version-accurate recipes for driving the coding-agent CLIs from a leaf
subagent during dispatched implementation/review work. Re-read `codex exec --help`
and `claude --help` if you bump versions — flags shift between releases; the ones
below were confirmed on Codex 0.146.1 and Claude Code 2.1.225 (Anthropic).

## Codex CLI (`codex exec`)

- **Codex runs via the `codex` binary ONLY — never from inside the Claude CLI.**
  Do not wrap codex in `claude -p "...run codex..."`; nested CLIs split HOME/auth
  context and double the failure surface. One coding CLI per invocation: the `codex`
  bin is the only sanctioned runner for codex models; `claude` is only for Claude
  models. When a profile's SOUL.md routes work through Codex, name the `codex`
  binary explicitly so a cold reader cannot pick the wrong runner.

```bash
export CODEX_HOME=/home/liam/.codex   # REQUIRED: a sandboxed/Hermes-shell HOME breaks codex auth
cd /home/liam/Projects/<REPO>          # into the checked-out topic branch
codex exec --skip-git-repo-check \
  --sandbox danger-full-access \
  -C /home/liam/Projects/<REPO> \
  -c model_max_turns=150 \
  "<self-contained spec-driven prompt, then run the verification gate and iterate>"
```

- **FOOTGUN: `--max-turns` (and `-t`) are INVALID flags** in 0.146.x — they exit 2 with
  `error: unexpected argument '--max-turns' found`. The turn cap is a **config override**:
  `-c model_max_turns=NN`, not a CLI flag. Do not pass `--max-turns`.
- `--skip-git-repo-check`: needed when the working tree is a checkout with unrelated
  dirty files (Codex otherwise refuses).
- Sandbox: `danger-full-access` is right for a local build that must write inside the
  repo and run tools (pwsh/compilers). Prefer `workspace-write` or `read-only` for
  riskier/network-touching tasks.
- If codex stops before finishing, resume the session: `codex exec resume --last`.

## Claude Code as an independent reviewer (`claude -p`)

Useful for a genuinely independent second-model verdict (different model than the
implementer). For a read-only review (no writes to the repo):

```bash
export HOME=/home/liam              # if the shell's $HOME doesn't hold ~/.claude* credentials
cd /home/liam/Projects/<REPO>
claude -p --model claude-opus-4-8 \
  --output-format text \
  --permission-mode bypassPermissions \
  "<READ-ONLY review prompt: assess X against SPEC, do NOT modify/run/network, structured PASS/PARTIAL/FAIL verdict>"
```

- Model is selectable by alias (`opus`, `sonnet`) or full id (e.g. `claude-opus-4-8`).
- On this host `claude-opus-4-8` is the available Opus (the CLI's own tip says to use
  Opus 4.8 when the default `claude-opus-5` is unavailable).
- Even in `bypassPermissions`, put "do not modify/create/delete any file, do not run
  the code/tests, do not network to <third party>" in the prompt when you want a pure
  review. Verify afterward that the working tree is unchanged (`git status --short <dir>`).

## Claude Code configuration (v2.1.273+)

Setting the default model in settings.json:

```bash
claude config set model opus
```

The `-g` (global) flag was **removed in v2.1.273+** — `claude config set -g model opus`
errors with `unknown option '-g'`. The bare `claude config set model opus` writes
`"model": "opus"` to `~/.claude/settings.json`. For direct file edit (no CLI round-trip):

```bash
sed -i 's/"model": "sonnet"/"model": "opus"/' ~/.claude/settings.json
```

The settings file uses plain aliases (`opus`, `sonnet`, `haiku`), not full model IDs.
The CLI resolves the alias to the latest available model the user's plan allows.
To see the exact resolved model ID: run `/model` inside an interactive session and
select the model, then run `/status` to read the id in use.

## PowerShell verification gotchas

- **Parse check requires pre-initialized `$err`.** `[ref]$err` on an undefined variable
  throws `InvalidOperation: [ref] cannot be applied to a variable that does not exist`,
  so `ParseFile` never runs and the `else` branch spuriously prints `PARSE OK`. Always:
  ```bash
  pwsh -NoProfile -Command "\$err=\$null; \$null=[System.Management.Automation.Language.Parser]::ParseFile('<file>.ps1',[ref]\$null,[ref]\$err); if(\$err){\$err|ForEach-Object{\$_.Message}}else{'PARSE OK'}"
  ```
- Reading Pester counts: `Invoke-Pester ... -Output None` suppresses the summary; capture
  the definitive line with `-Output Detailed | grep 'Tests Passed:'`. A `$count =
  Invoke-Pester ...; $count.PassedCount` capture can come back empty when the script under
  test writes to the console — the `Tests Passed: N` line is authoritative.

## Verification + git landing discipline (self-reports are not proof)

- A subagent's "green / completed / ALL OK" is a SELF-REPORT — re-run the actual gate
  yourself (Pester, parse, `git diff`, presence grep) before accepting.
- One owner per file: if two subagents are simultaneously editing the same files
  (e.g. an earlier dispatch that "completed" while a re-dispatch is still writing),
  kill the redundant process to stop a race — watch file mtimes jumping.
- Landing flow that works: topic branch → verify → `git merge --ff-only <branch>` into
  `main` → `git push origin main` → `git branch -d <branch>`. Verify remote heads with
  `git ls-remote --heads origin main`.
- A branch created only locally (`git checkout -b`, never pushed) gives a **harmless**
  `error: ... remote ref does not exist` / `failed to push some refs` on `git push -d`;
  confirm with `git ls-remote --heads origin <branch>` (empty = absent) rather than
  treating the push error as a real failure.