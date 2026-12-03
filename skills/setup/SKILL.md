---
name: setup
description: "Show or change Locky's model and reasoning preferences."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/setup-pstack (MIT), © 2026 Michael Denyer. -->

Read [Fleet's Locky configuration](../locky-models.md) and the user's override at `~/.config/locky/models.md`, if present. Find Fleet's file in the checkout at `skills/locky-models.md` if this skill was copied. Check which choices the runtime supports and show the effective choice. If asked to change it, edit only the requested override lines and read them back. Apply it through a supported setting or show where to select it. Ask before restarting or switching providers.
