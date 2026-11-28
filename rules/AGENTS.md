# Global agent rules

`install-skills.py` links this file into Codex (`~/.codex/AGENTS.md`) and
Grok (`~/.grok/AGENTS.md`), and imports it into `~/.claude/CLAUDE.md`.
Edit it here, then `git pull` on each machine.

## Pull requests

After you open a PR or push to one, call T3's `watch_pull_request` on it
and end your turn. On each wake:
- Failed checks: read the logs, fix the cause, push, and end your turn again.
- New review comments: handle them the same way.
- All checks passed: tell me the PR is done, with its link, then call
  `unwatch_pull_request`.
Never say a PR is done while a check is pending or failing.
Outside T3 Code, run `gh pr checks <number> --watch` instead.

## Models

For Grok, use `grok-4.6`. Don't use `grok-4.7` or `grok-4.7-build-fast`,
even when a skill or doc says to pick the newest Grok model.
