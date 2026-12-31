# Evaluate a variant

Scale the design to the change. Skip full evaluations for mechanical fixes and use only controls that can change the decision.

1. Preregister: freeze variants, tasks, grading checks, exclusion rule and promote threshold before running. Pair each variant with an unmodified control on identical task and model cells. Add a negative-control task if the change could over-trigger. Prefer deterministic checks; add a short rubric only for subjective dimensions.
2. Keep candidates blind. Their prompts, paths and names must not reveal an evaluation, other candidates or the rubric. Prompts read like organic user requests and never ask candidates to list which skills or principles they used.
3. Run candidates in separate sanitized directories. Pilot the baseline once to rule out ceiling or floor effects. Repeat cells when variance could flip the result and call gaps inside noise inconclusive.
4. Grade deterministically first. Use one blinded judge from a different model family only for what checks cannot decide, seeing outputs by sanitized label and swapping order across two passes.
5. Verify adherence from transcripts and files actually read, not self-report. Report all assigned runs before any per-protocol slice.
6. Read every candidate output yourself and compare with the judge. Disagreement means bias or an ambiguous rubric.

Report variants, checks, per-candidate notes, verdict, your synthesis and promote, trim or reject.
