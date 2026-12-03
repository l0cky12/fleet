# Locky

Locky is a set of 71 skills for the agents that run your fleet, maintain repos, manage your homelab, and draft documents and messages. You can start with one skill and a plain request.

## Install

Ask your agent: “In my Fleet checkout, preview the Locky install for the agent I am using, then install it here.” Or run this from the Fleet folder:

```sh
python3 scripts/install-skills.py --locky --dry-run
python3 scripts/install-skills.py --locky
```

Use `--agents codex`, `--agents claude`, `--agents grok`, or `--agents hermes` to select one runtime. If you use Claude and Grok together, select them together with `--agents claude,grok`. Grok can read the same skill links as Claude. Restart the chat so it sees the skills. The installer links the skills to your Fleet checkout. A later `git pull` updates linked files. Rerun the installer to pick up new skills.

If you installed Locky for Grok first and later added all the skills to Claude, use `--locky --uninstall --agents grok` to remove the extra Grok links. Grok can still read the Claude links.

Most skills use their short names, such as `how` and `fix-ci`. When a name matches an existing Fleet link, `--locky` switches that link to Locky. Skills installed outside this Fleet checkout are skipped unless you request `--force`, which backs them up. If pstack's automatic routing is still enabled, turn it off in pstack's settings to save tokens.

Use `--locky --uninstall` to remove the pack's links. For links shared by Claude and Grok, select Claude or both agents. To return to ordinary Fleet skills, run the regular installer afterward. If you installed the old prefixed links, remove them with `--locky --uninstall` before reinstalling. If you used `--copy`, ask the agent to remove just the copied Locky folders.

## Use

| Goal | Example request |
| --- | --- |
| Check a host or make a small change | `$locky-mode Check why the print queue is stuck and show me a safe way to verify the fix.` |
| Understand a setting or service | `$how Explain where the backup goes after I click Run.` |
| Fix a failed pull request check | `$fix-ci Fix the failed check on this branch and show what passed.` |
| Verify a result directly | `$principle-prove-it-works Check that the backup really contains last night's files.` |
| Pick a skill | `$locky-help Which skill should I use to hand a task back to my fleet agent?` |

In Codex and T3 Code, pick the skill from the `$` menu or type its name. In a runtime with slash commands, use `/locky-mode` or the matching slash name. If a runtime does not offer it in the menu, say “Read and use the locky-mode skill.” [All 71 skills](locky-skills.html)

## Models and cost

The [Locky model configuration](locky-models.md) holds Fleet's model and effort defaults for the whole pack. Use `$setup` to see the effective choice or request a change in your personal override, `~/.config/locky/models.md`. Use your model picker to set the model for the current chat.

Skills are designed for explicit use. Codex and Claude are configured to leave them out of automatic skill selection. Other runtimes handle that metadata according to their own rules. Locky has no startup hook. The swarm skill can use extra agents when you explicitly request them.

## Source and measurements

Locky began as a one-time snapshot of [pstack-claude at 659af62](https://github.com/michael-denyer/pstack-claude/tree/659af623a39f8265119e79eff784bf9338f39d58). Fleet owns subsequent changes and does not track or sync upstream releases. Individual upstream ideas can be adopted as deliberate Fleet edits.

The ported skills include attribution headers. The [original notice](NOTICE.md), [skills notice](NOTICE-skills.md), and MIT licenses for [pstack](LICENSE), [Cursor Team Kit](LICENSE-cursor-team-kit), and [Thermos](LICENSE-thermos) are included. See the [inventory and prototype results](inventory.md).

Run `python3 scripts/test-locky.py` from Fleet's checkout to check installer and collector behavior in temporary profiles.
