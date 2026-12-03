---
name: locky-what-did-i-get-done
description: "Summarize a person's commits in a date range."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/what-did-i-get-done (MIT), © 2026 Cursor and Michael Denyer. -->

Confirm the repo, author, and dates using available context. Read matching commits and related PRs. Group them by outcome and give each a short plain description with links. Distinguish work that shipped from work still on a branch. Mention important work that could not be verified through history.
