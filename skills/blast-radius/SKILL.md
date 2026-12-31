---
name: blast-radius
description: Use when asked what a change could break or who depends on it.
---

1. Describe the behavior that changes and the assumption that makes it safe.
2. Trace one real caller through the change. Check less obvious consumers such as saved data, older clients and background jobs.
3. Pick the most consequential failure. If allowed, test it with a small example on both versions. Respect review-only and no-test requests.
4. Report who is affected, how to reproduce the failure and the smallest safeguard. Separate observed failures from plausible risks. Say what remains untested.
