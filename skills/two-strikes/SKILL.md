---
name: two-strikes
description: Use after two distinct attempted fixes fail to resolve the same underlying error.
---

# Rethink a failing fix

Count distinct fixes that fail the same check across turns. Log reads, unrelated failures and unavailable tests don't count.

After two misses:

1. **Recap** both fixes and what each ruled out. Confirm the test ran against the changed code.
2. **Test a different explanation.** Start with the smallest check that distinguishes it from the old one.
3. **Continue** independently within scope if evidence supports it. Otherwise report the blocker and alternatives.
4. **Verify** the original failure and disclose untested paths. Reset only after a new diagnosis or confirmed fix.
