# fleet

This repo describes every machine on the tailnet except wazuh, and it holds the agent skills and global rules for those machines. Clone it on a new machine and run one command to get your skills into Claude Code, Codex, Grok, and Hermes.

| Folder | What's in it |
|---|---|
| [`machines/`](machines/README.md) | One page per machine, plus [`tailnet.md`](machines/tailnet.md), a generated table of every Tailscale device. |
| [`skills/`](skills/README.md) | One folder per skill. [`skills/README.md`](skills/README.md) lists them. |
| [`rules/`](rules/AGENTS.md) | Global rules every agent follows on every repo, such as waiting for a PR's checks to pass before calling it done. |
| [`scripts/`](scripts) | The tools that build and deploy this repo. |

## Set up a new machine

Tell an agent: "Read ~/fleet/INSTALL.md and follow it." It installs fleet's skills and the pinned third-party packs. Or do it by hand:

```bash
git clone git@github.com:l0cky12/fleet.git ~/fleet
cd ~/fleet
python3 scripts/install-skills.py --dry-run     # preview
python3 scripts/install-skills.py --plugins     # link skills, install the Matt Pocock plugin
bash scripts/host-facts.sh                      # paste into machines/<host>.md
```

Skills are symlinked into the repo, so `git pull` updates them everywhere. Each agent gets these skills:

| Agent | Skills dir | Gets |
|---|---|---|
| Claude Code | `~/.claude/skills` | custom skills and council. Matt Pocock comes in as a plugin (`--plugins`). |
| Codex | `~/.codex/skills` | custom skills and every vendor pack |
| Grok | `~/.grok/skills` | nothing when Claude Code is present, because Grok already reads `~/.claude/skills` |
| Hermes | `~/.hermes/skills/fleet` | custom skills that aren't already there |

The installer also sets up [`rules/AGENTS.md`](rules/AGENTS.md) as the global rules for Codex and Grok:

| Agent | How it gets the rules |
|---|---|
| Claude Code | It doesn't. The installer removes the sections Fleet used to put in `~/.claude/CLAUDE.md`, and deletes the file if nothing else is in it. It saves a copy in `~/.fleet-backup/` first. |
| Codex | `~/.codex/AGENTS.md` links to it |
| Grok | `~/.grok/AGENTS.md` links to it |

Edit the rules in this repo, commit, and `git pull` on each machine. Don't put repo-specific rules here; those go in that repo's own `AGENTS.md`.

A rule can't change which model Grok runs, so the installer also sets two lines in `~/.grok/config.toml`: `models.default` to the Grok model the rules name, and `features.campaigns = false`. Grok's server sent a campaign that made grok-4.7 the default, and a campaign outranks `config.toml`, so campaigns have to be off for the pin to hold. The installer changes only those two lines, backs up the old file to `~/.fleet-backup/`, and skips the file if it can't make the change safely. The model comes from `GROK_MODEL` in `scripts/install-skills.py`. When the rules change model, change it there too; `scripts/test-install-skills.py` fails until both match. The weekly sync puts the two lines back if they change. To try another model for one session, run `grok -m <model>`.

Flags: `--agents claude,codex` limits targets, `--copy` copies instead of linking (use it on Windows), and `--force` backs up a conflicting real folder to `~/.fleet-backup/`. `--uninstall` removes the links this script made and Fleet's old sections in `~/.claude/CLAUDE.md`. It leaves the two Grok config lines in place.

## Install pstack

Fleet uses the [pstack](https://github.com/michael-denyer/pstack-claude) plugin for `poteto-mode`, `thermos`, `unslop`, `babysit`, `fix-ci` and the rest of the pstack skills. It replaced Locky, Fleet's old fork of pstack. Install it with `bash scripts/install-pstack.sh`, which [INSTALL.md section 3c](INSTALL.md#3c-pstack-native-plugin-not-a-pack) explains. The weekly sync runs it too. The fleet installer removes links to skills that were deleted from this repo, so the old Locky links go away on the next run.

## Keep it current

| When | Run on | Command |
|---|---|---|
| You added, removed or renamed a skill | any | Add or fix its row in `skills/README.md` and `skills/manifest.json`, then `python3 scripts/test-catalog.py` |
| A machine joined or changed | hermes | `python3 scripts/tailnet-snapshot.py` |

Then commit. Don't run `scripts/collect-skills.py` for now. It still writes the old `skills/custom` and `skills/vendor` layout and overwrites `skills/README.md` and the manifest, so it would undo the flat layout. The next section describes what it does.

CI runs `.github/workflows/check.yml` on every push and pull request. Run the same checks locally with `python3 scripts/test-catalog.py && python3 scripts/test-teach-visual.py && python3 scripts/test-install-skills.py`.

## Where the skills come from

| Source on hermes | Goes to | Rule |
|---|---|---|
| `~/.hermes/skills` | `skills/custom` | Everything except Hermes's bundled skills, hub installs, copies of vendor packs, and `wazuh*` skills |
| claude.ai synced skills | `skills/custom` | Only skills marked as created by you |
| `~/.local/share/ai-skills` ([fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills)) | `skills/custom` | Skills that aren't in a vendor pack. Set `AI_SKILLS_DIR` to use another clone. |
| Claude Code `mattpocock-skills` plugin | `skills/vendor/mattpocock-skills` | Full plugin snapshot, without `node_modules` |
| `~/.claude/skills/council` | `skills/vendor/council` | Theo Browne's council skill, MIT |
| `~/.codex/skills` | `skills/vendor/codex-loose` | Codex skills that aren't in the packs above |

Grok's only extra skills come from the Matt Pocock plugin, which is already covered.

This repo is private, and it should stay that way. The Hermes skills include work and personal email addresses, Google Cloud project IDs, and internal hostnames.
