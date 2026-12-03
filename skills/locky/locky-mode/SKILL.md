---
name: locky-mode
description: "Run an everyday Fleet, homelab, docs, or repo task in one pass."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/poteto-mode (MIT), © 2026 Lauren Tan and Michael Denyer. -->

1. State the outcome and one way the owner could tell it worked. Read the applicable Fleet and project rules. Ask for the target host, account, or repo only if the evidence leaves a consequential ambiguity.
2. Keep one agent responsible. Make the smallest authorized change. Use a dry run, test account, or copy first when access, data, money, other people's messages, or a live service could be affected. Follow the repo's approval and PR rules.
3. Run the check that matches the owner's real use. For a failed fix, test the assumption before trying another patch. When handing off, name the exact file or branch, next action, and remaining risk.
4. Report what changed, the proof, and what needs the owner. Use plain words and link the actual artifact.
