# Locky model configuration

Choose the matching runtime in your model picker. Use the same model for a helper if you explicitly request one. One agent works by default.

For a review of access, backups, or a complicated code change, consider a stronger model in the same session. A second opinion is worth a separate run when you need an independent judgment.

```text
codex: gpt-6-luna
claude: haiku
grok: grok-4.6
hermes: cheapest-enabled
default effort: medium
arena judges: claude/claude-opus-5-5, codex/gpt-6.2-sol @xhigh
```

`cheapest-enabled` means the lowest-priced model already enabled for that agent that can do the job. If the recommended model is unavailable, use an enabled budget model on the same provider. Keep Grok on `grok-4.6` when using Grok. Use the closest supported effort if the runtime lacks medium and say what was selected.

To override a choice, put the changed lines in `~/.config/locky/models.md`. For example, `codex: gpt-6.2-sol` changes Codex only. A model line can also specify effort, as in `codex: gpt-6-luna @low`. Blank or absent lines use the defaults above. Use the owner's explicit choice for a run when given. If a runtime has no model or effort controls for helpers, report the setting it actually uses.

Arena uses the runtime defaults for candidates. For its read-only judge, try the listed judges in order, skipping ones from the same provider as the coordinator. A judge without an effort override uses the default effort. Raise a candidate's model only when requested.
