# Locky

Locky is a set of 68 short instructions for the agents that run your fleet, maintain repos, manage your homelab, and draft documents and messages. It adapts pstack for one agent working in the current session. You can start with one skill and a plain request.

## Install

Ask your agent: “In my Fleet checkout, preview the Locky install for the agent I am using, then install it here.” Or run this from the Fleet folder:

```sh
python3 scripts/install-skills.py --locky --dry-run
python3 scripts/install-skills.py --locky
```

Use `--agents codex`, `--agents claude`, `--agents grok`, or `--agents hermes` to select one runtime. If you use Claude and Grok together, select them together with `--agents claude,grok`. Grok can read the same skill links as Claude. Restart the chat so it sees the skills. The installer links the skills to your Fleet checkout. A later `git pull` updates linked files. Rerun the installer to pick up new skills.

If you installed Locky for Grok first and later added all the skills to Claude, use `--locky --uninstall --agents grok` to remove the extra Grok links. Grok can still read the Claude links.

Use `--locky --uninstall` to remove the pack's links. For links shared by Claude and Grok, select Claude or both agents. If you installed with `--copy`, ask the agent to remove just the copied Locky folders. Locky leaves existing skills and global rules in place. A conflicting skill is skipped unless you request `--force`, which backs it up. If pstack's automatic routing is still enabled, turn it off in pstack's settings to save tokens.

## Use

| Goal | Example request |
| --- | --- |
| Check a host or make a small change | `$locky-mode Check why the print queue is stuck and show me a safe way to verify the fix.` |
| Understand a setting or service | `$locky-how Explain where the backup goes after I click Run.` |
| Fix a failed pull request check | `$locky-fix-ci Fix the failed check on this branch and show what passed.` |
| Verify a result directly | `$locky-principle-prove-it-works Check that the backup really contains last night's files.` |
| Pick a skill | `$locky-help Which skill should I use to hand a task back to my fleet agent?` |

In Codex and T3 Code, pick the skill from the `$` menu or type its name. In a runtime with slash commands, use `/locky-mode` or the matching slash name. If a runtime does not offer it in the menu, say “Read and use the locky-mode skill.” [All 68 skills](locky-skills.html)

## Models and cost

Use `$locky-setup-locky` to see the budget model and medium effort for your runtime, or ask it to change your preferences. The [default model sheet](locky-setup-locky/references/models.md) explains how to override choices in one file, `~/.config/locky/models.md`. Use your model picker to set the model for the current chat.

Skills are designed for explicit use. Codex and Claude are configured to leave them out of automatic skill selection. Other runtimes handle that metadata according to their own rules. Locky has no startup hook. The swarm skill can use extra agents when you explicitly request them.

## Source and measurements

Locky is adapted from [pstack-claude at 659af62](https://github.com/michael-denyer/pstack-claude/tree/659af623a39f8265119e79eff784bf9338f39d58). Each skill has an attribution header. The [original notice](NOTICE.md), [skills notice](NOTICE-skills.md), and MIT licenses for [pstack](LICENSE), [Cursor Team Kit](LICENSE-cursor-team-kit), and [Thermos](LICENSE-thermos) are included. See the [inventory and prototype results](inventory.md).

Run `python3 scripts/test-locky.py` from Fleet's checkout to check installer and collector behavior in temporary profiles.
