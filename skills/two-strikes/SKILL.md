---
name: two-strikes
description: Use after two distinct attempted fixes fail to resolve the same underlying error.
---

# Reassess after two failed fixes

Count a miss when a changed fix fails its relevant verification. Repeated log
reads, unrelated failures and an unavailable test environment are not misses.
Carry the count across turns for the same symptom.

After two misses, stop patching briefly. Summarize the failing check, both
changes and what each result ruled out. Check that the test exercised the
changed path and the intended version. Inspect the smallest useful log excerpt
and expand it if context is missing.

Identify a different explanation and a test that distinguishes it from the
old one. Run the safest informative check first. Continue independently if the
evidence supports a new approach within scope. Preserve unrelated work.
Reset the count only for a materially new diagnosis or a verified resolution.

If blocked, report the missing evidence or decision and viable alternatives.
Do not repeat the same patch under a different name. Verify the original
failure before claiming success and disclose any untested path.
