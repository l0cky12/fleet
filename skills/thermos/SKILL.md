---
name: thermos
description: "Review a change for breakage and maintenance cost in one session."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/thermos (MIT), © 2026 Cursor and Michael Denyer. -->

Pin the scope: the PR, branch, or named files. Gather the diff once, from `git merge-base HEAD origin/<base>`, plus untracked files and the callers both reviews need. Say what the change is meant to do.

Run the checks first, then apply the checklists from the installed [thermo-nuclear-review](../thermo-nuclear-review/SKILL.md) and [thermo-nuclear-code-quality-review](../thermo-nuclear-code-quality-review/SKILL.md) skills in this session, one after the other. Reuse the evidence you gathered for both. This is the default, and it is read-only.

Use two parallel helpers only when the owner asks. Give each the same scoped diff and context, one skill each, with a separate output path, and tell them to review without editing, committing, pushing, or commenting. Run them on the reviewer for the model that wrote the change, from the [Locky model configuration](../locky-models.md), unless the owner overrides it.

For a high-risk change (logins, permissions, money, other people's data, data loss, or a migration), do not judge it only yourself. Run the same scoped diff past a read-only reviewer on the other provider: `gpt-6.1-sol` for work Claude wrote, `claude-opus-5-5` for work GPT wrote (see the [Locky model configuration](../locky-models.md)). Never use Grok. Or tell the owner a person should review it. The review stays open until one of them finishes.

Combine the findings by cause, not by reviewer. Deduplicate them and rank by owner impact. A finding both reviews reached weighs more. Settle a disagreement yourself with evidence and say what decided it. Report the verdict first, then the findings with `file:line`, evidence, and the smallest fix, then the checks you ran and the gaps left. Do not restate helper summaries the owner already saw. A timeout, error, or empty helper reply is a gap, never an approval.
