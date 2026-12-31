---
name: hunt
description: Use for open-ended optimization hunts and recurring autonomous investigations.
---

# Bound autonomous investigations

Do not cap ordinary implementation or a requested exhaustive audit. Honor
explicit budgets and completion criteria.

- State the goal, evidence of success, baseline and scope before starting.
  Default to three rounds or 30 minutes, whichever comes first. Record an
  absolute deadline with timezone. For recurring work use one shared budget
  across wakes. Never create a schedule without a request.
- Before each round check the deadline, remaining budget and prior results.
  Test one new hypothesis with comparable inputs. For performance changes,
  repeat noisy measurements and check correctness. For research, count new
  verified evidence. A small reproducible improvement can matter.
- Wait for jobs to finish instead of repeatedly checking status. Read summaries
  and matching lines first. Keep complete evidence available for follow-up.
- Record hypothesis, result, elapsed time, remaining rounds and consecutive
  misses. Stop at success, budget exhaustion, two consecutive rounds without
  meaningful progress or no viable new hypothesis.
- Persist that record in the task before returning. If a recurring run cannot
  recover its budget, pause investigation instead of resetting it. At a stop,
  disable only this hunt's own authorized schedule and verify it. If unavailable,
  report that the schedule may still wake and do no further work on later wakes.
- Report baseline, best verified result, uncertainty, reason for stopping and
  the next promising experiment. Do not extend the budget automatically.
