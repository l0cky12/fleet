# Provider-bias recusal

When the user asks to evaluate or compare AI providers, and the orchestrator's
own model provider is among the candidates being considered, the orchestrator
MUST NOT make the recommendation directly. The user has corrected this once:
"Don't use GLM because you are using a GLM model. You're going to be biased
towards them."

## Rules

1. **Recognize the conflict at the routing decision.** Before picking a specialist
   or giving an opinion, check whether your own session model's provider is in the
   comparison set. If it is, you are conflicted.
2. **Delegate to a neutral researcher.** Route the comparison to a specialist
   that does NOT share your model provider (oracle by default for read-only
   research). The delegation contract must explicitly exclude your own provider
   from the recommendation and state the recusal reason.
3. **Never argue the objection.** The user is right about this — do not defend
   your provider or attempt a "fair" comparison yourself. Hand it off.
4. **Bind text-deliverable contracts for survival.** When the research profile
   produces a text report, require it be posted as a task comment (durable).
   Files written to scratch workspaces are cleaned up on task completion and
   may not survive as attachments. See `references/file-deliverable-recovery.md`
   §Prevention for the full contract pattern.
