---
name: hunt
description: Use for open-ended optimization hunts and recurring autonomous investigations.
---

# Run a bounded investigation

1. **Set the goal.** Record the baseline, success criteria and deadline with timezone. Default to three rounds or 30 minutes, whichever comes first.
2. **Test one idea per round.** Compare like inputs, repeat noisy measurements and verify correctness. Wait for completion. Read summaries before full logs.
3. **Track progress.** Save results, time, rounds left and consecutive misses in the task. Resume the same budget across wakes. Pause if it's missing.
4. **Stop** at success, the limit, two unproductive rounds or no new idea. Disable and verify only this hunt's authorized schedule. If that fails, flag it and skip future wakes.
5. **Report** the best verified change, uncertainty, stop reason and next experiment.

Honor explicit budgets. Never extend or schedule work unasked. Exempt ordinary builds and requested exhaustive audits.
