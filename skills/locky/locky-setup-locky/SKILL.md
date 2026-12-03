---
name: locky-setup-locky
description: "Show or change Locky's model and reasoning preferences."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/setup-pstack (MIT), © 2026 Michael Denyer. -->

Read the [default model sheet](references/models.md) and the user's override at `~/.config/locky/models.md`, if present. Detect the runtime and check which models and effort settings it offers. Show the effective choice. If asked to change it, update only the requested lines in the override and read them back. Apply the choice through a supported runtime setting or show the owner where to select it. Never restart or switch providers without authorization.
