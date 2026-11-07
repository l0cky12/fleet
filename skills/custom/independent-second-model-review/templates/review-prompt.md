# Independent Second-Model Review Prompt Template

Copy this template and fill in the bracketed fields. Tailor REVIEW QUESTIONS to the specific domain — replace the generic examples with 3–7 concrete questions whose answers would surface real defects. The more precise the questions, the sharper the review.

```markdown
ROLE
[You are a skeptical senior <DOMAIN> engineer. READ-ONLY: do not edit, stage, commit, push, or reload anything.]

CONTEXT
PR #[N] against [owner]/[repo] ([branch], merge-base [base]). Summary: [what the PR does].

Three-dot diff (`git diff origin/main...HEAD`) or key change description:
```diff
[paste or summarize the diff — embed the full diff for small changes]
```

Acceptance criteria (what "done" means):
1. [criterion 1]
2. [criterion 2]
3. [criterion 3]

REVIEW QUESTIONS (answer each with file:line evidence)
1. Scope: is the diff exactly the expected files and nothing else?
2. Correctness: [domain-specific question about the core logic]
3. Blast radius: could this change affect any other part of the system?
4. Tests: do the tests actually catch regressions, or are they tautological?
5. [additional domain-specific question]
6. [edge case analysis question]

For each defect, state:
- The file:line where it's visible
- The mechanism of the failure (what happens now, and why it's wrong)
- The concrete fix (what should happen instead)

VERDICT FORMAT
End with: VERDICT: APPROVE or VERDICT: CHANGES REQUIRED, followed by a numbered defect list (severity: blocker/major/minor/nit, each with file:line and concrete fix). Evidence or silence — no speculation stated as fact.
```

## Usage

- Write the filled prompt to a versioned file path: `/tmp/review-<feature>-r<N>.md`
- Dispatch via `$(cat /tmp/review-<feature>-r<N>.md)` through the chosen reviewer CLI
- For re-review rounds, prefix the prompt with the PRIOR ROUND section (see SKILL.md §5b) and set REVIEW QUESTIONS to only check whether the fix is correct and nothing regressed.
