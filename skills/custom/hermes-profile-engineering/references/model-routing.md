# Profile model routing: config.yaml, not SOUL.md

## The rule

- A profile's model, provider, and reasoning live in its `config.yaml` (`model.default`, `fallback_model`, `agent.reasoning_effort`), never in SOUL.md. SOUL.md is identity and behavior; it does not route requests.
- When asked to "put the model in SOUL.md", read the profile's config.yaml first — the setting already lives there or belongs there. A model line in SOUL.md is decoration that silently diverges from what the runtime uses.
- Preserve the user's exact provider/model/reasoning names when applying a change — never silently translate or "repair" a model label.

## Inventory all profile models in one command

```sh
for p in /home/hermeswebui/.hermes/profiles/*/; do
  echo "== $p"
  grep -A2 '^model:' "$p"/config.yaml
  grep -i '^  reasoning_effort' "$p"/config.yaml
done
```

`agent.reasoning_effort: high` sits under `agent:` in the same config.yaml, separate from `model:`. Check both when auditing or setting quality.

## Coder/reviewer model diversity

In a code-then-review pipeline (this user: forge builds, argus reviews), keep the reviewer on a different provider/model than the coder. A same-model reviewer shares the coder's blind spots and adds no error diversity.

- Never put "when coding, switch to model X" into the REVIEWER's SOUL.md — the reviewer stays on its native model; the diversity is the point.
- Same-model agreement is not evidence; the reviewer must cite test output/diffs, and review rounds have a cap (this user: max 3) or they become an infinite nitpick loop.

## This user's standing setup (verified 2026-09-24/25)

- Coding profiles: forge (backend), vista (frontend), anvil (DevOps), talos (dotfiles) → `anthropic/claude-opus-5.5` on openrouter, `reasoning_effort: high`.
- Reviewer: argus → deepseek (flash or pro), deliberately NOT opus.
- Review is advisory-only: argus never implements the fix.
- Profiles that model on deepseek and do NOT code: oracle, scribe, prometheus, daedalus (admin), hephaestus (profile builder), wazuh, wiki-researcher, work-email-manager.
- Mirror of the user's dotfiles workflow: codex builds, opus reviews.

## Pitfall

SOUL.md mentions of "tools" and "code" (e.g. forge/anvil have `tools: ["bash", "git", "codex-cli", "claude-code-cli"]`) describe behavior, not model choice. To change WHICH model does the coding, edit config.yaml — do not add model directives to a SOUL.md.
