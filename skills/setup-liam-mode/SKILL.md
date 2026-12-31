---
name: setup-liam-mode
description: Use when asked to view or customize Liam Mode's models, effort levels, review gates or validation share.
---

# Setup Liam Mode

Customize Liam Mode through one override file instead of editing the shipped skill. Default path: `~/.config/liam-mode/overrides.md`. Use another path only if Liam names it.

1. Show the current effective settings: the shipped defaults in `../liam-mode/references/agents.md`, `../liam-mode/references/personal.md` and `../liam-mode/references/validation.md`, plus any existing override file. Check which models are actually available without exposing credentials.
2. Ask only about settings Liam wants changed. Customizable: model and effort per assignment, validation share, number of independent reviewers by risk level, fresh versus reuse rules, and release gates.
3. Write only the changed entries to the override file, one line each, such as `Independent correctness review: Astra, xhigh`. Back up an existing file first. Never touch global provider settings, pstack routing, credentials or the shipped skill files.
4. Read the file back and show Liam the result. State that overrides take effect only for sessions that read them, and that nothing is verified on a running agent until a test task uses them.

Overrides may tighten or reorder defaults. Reject any entry that lets an implementing agent count as its own independent reviewer or that opens a blocked release gate. Explicit instructions in a task still win over the override file.
