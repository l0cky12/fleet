---
name: benchmark-checklist
description: "Check a speed or size number before you report it or act on it. Use when you measure a before-and-after, a regression, a build time, or the token or usage cost of a change."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/benchmark-checklist (MIT), © 2026 Lauren Tan and Michael Denyer. -->

# Benchmark checklist

Use this before you report a number or act on one. Lead with the verdict: faster, slower, no measurable difference, or inconclusive. Then give the number, its unit, the run count, the range, and the limiter (the one thing that sets the speed).

## Before you run

1. Write the claim in the words you would ship, for example "the Windows installer builds 30% faster on the same CI runner." The seven questions test that sentence. Also write what result would change the decision.
2. Read the timing script. Note what it times, counts, and skips.
3. Check the load and the core count with the system's own tools, for example `uptime` and `nproc` on Linux. If something else is busy and you cannot stop it, run both sides interleaved and say so in the report.
4. Save the baseline before you change any code, so the before number exists.

## The questions

1. **Why not double?** Name the limiter. Profile in a run you do not report, because profilers and tracers slow the work down. Use CPU per process (`top`, `pidstat`), a runtime profiler (`node --cpu-prof`, `py-spy`, `perf`), I/O wait, and syscall counts (`strace -c` on Linux), then map the hot spot to source. Watch the load generator too: if it saturates first, you measured the load generator. If a change did not move the number, the limiter explains why, so find it before you call the change useless.
2. **Was it tuned?** Run every side the way production runs it: release builds, production flags and env, batching and transaction settings, connection pools, caches as warm or cold as production sees them, and the same versions and data. If one side runs on defaults, you compared configurations, not implementations. A limiter that is a setting (a commit per row, a debug build, a missing index) means that side is untuned. Tune it and measure again before you pick a winner. If you cannot tune it, do not pick a winner from that run. When the user is choosing what to adopt, narrowing the claim to the code as it ships today does not fix this, because they adopt the option, not today's settings.
3. **Did it break limits?** Do the arithmetic. Compare bytes per second with disk and network bandwidth, operations per second times cost per operation with your cores, and the time saved with the time the changed piece took. Removing a piece that takes 10% of the run can make the run at most about 11% faster. A result past a limit measured something other than the work, such as a cache, a no-op, or a bug.
4. **Did it error?** Count failures and non-success responses, and check that outputs are correct, not just present. Rejections are often fast, and timeouts and retries are slow. If the script does not count errors, add the count.
5. **Does it reproduce?** Run each side at least 5 times, alternating (A, B, A, B, and so on) so warmup, lazy initialization, caches, and drift favor neither. Report the median and range. A gap smaller than the run-to-run variation is no measurable difference. When the call is close, use a rank-sum test or the harness's own statistics.
6. **Does it matter?** Next to any micro result, measure the end-to-end path a user waits on, with realistic data sizes and concurrency, and report the micro result as a share of the whole. A helper that takes 1% of a request can make the request at most 1% faster, however fast the helper gets.
7. **Did it even happen?** Confirm the work ran inside the timed region: the request reached the server, the rows were written, the bytes were read, and the code used the result. Lazy code (generators nobody iterates, promises nobody awaits, results the JIT can discard) and timeouts produce numbers for work that never happened.

## Quick ballpark

If the user asks for a rough number, one run is enough. Still check questions 4 and 7, and label the number "one run, rough." If the number looks wrong, run the full check. A choice between options is never a ballpark. Run the full check.

## Report and done

- Put one primary number and a before and after table in the PR body. Put the runs, range, and limiter in a linked note.
- Call the verdict inconclusive when you claim a gap but cannot name the limiter, when a side ran untuned, or when you could not check question 4 or question 7. Name the gap in one sentence.
- Fix only the measured cause. Do not widen timeouts or add retries to improve a number.
- Done means the real app or build was timed on the machine that matters, with the output pasted. Do not test on live services or real data. Remove names, account details, and secrets from any output you paste.
- A slow spot you do not fix goes in the project's issue tracker with its numbers.
- Write "unproven" next to any question you could not check. Do not guess.

Run the report through the [unslop](../unslop/SKILL.md) skill. For what a number should count, see [explain the number](../principle-explain-the-number/SKILL.md).
