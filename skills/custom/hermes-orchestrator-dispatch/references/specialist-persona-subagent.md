# Running a Specialist Profile Inside a Subagent

Use when the user names a specialist profile ("ask the wazuh profile", "run this past oracle") but
that profile is not reachable through the kanban/worker path. The profile is not just a prompt —
it is a SOUL.md plus a skills directory — so recreate that context deliberately.

## Preflight — confirm the kanban/worker path is actually down

Before committing to persona mode, verify the blocked path — the board alone is not evidence:

1. **Dispatcher liveness:** `ps aux | grep -i kanban | grep -v grep` (plus the gateway service status). No dispatcher process → cards never spawn a worker.
2. **Profile gateway/kanban mode:** `hermes profile list` shows each profile's Gateway state; inspect the profile's `config.yaml` for `kanban`/`kanban_mode` keys before invoking it with `hermes -z` — a kanban-mode profile only creates a card and exits.
3. **Fallback confirmed:** with the dispatcher down, `delegate_task` with the persona is the reliable route — the subagent returns the full deliverable in its final message, bypassing the card lifecycle entirely.

## Procedure

1. Build the contract as usual, then add one instruction at the top of `goal`:
   *"First read /home/liam/.hermes/profiles/<profile>/SOUL.md and every skill under
   /home/liam/.hermes/profiles/<profile>/skills/, and follow their conventions and required output
   format."* Absolute paths only — a child knows nothing of the conversation.
2. Paste the domain facts the specialist needs into `context` (environment, existing config,
   already-decided items it must not relitigate, prior accepted findings). Never say "read the
   earlier agent's output"; state the conclusion as established fact.
3. Name the deliverable and the schema. Advisory profiles return verdicts and proposals; they do
   not apply changes. Say that explicitly so the child does not try to reach a host.
4. On return, treat it as advisory input, not a finished answer — see the reconciliation rule
   below.

## Reconciliation rule

A specialist persona reasons from the facts you gave it plus whatever it can read. It will happily
invent identifiers (rule IDs, file paths, app names) that collide with reality, and it will propose
new artifacts for cases an existing one already covers. Before anything reaches the user or a host:

- Check every proposed identifier against ground truth and drop or renumber the collisions.
- Check whether an existing artifact already covers the case; if so, present that instead of the new
  proposal.
- Keep the specialist's reasoning, replace its bookkeeping with verified values.

## Pitfalls

- The subagent does not inherit the profile's model, tools, or memory — do not assume the persona
  grants capabilities (host access, API keys) the child was not given.
- Ask a narrow question and you get a narrow answer with no ground-truth pass. Where the specialist's
  answer will drive edits, ask it to enumerate the artifacts it proposes, then reconcile each one.
- Two specialists asked the same question is not verification. Agreement is only meaningful when
  they used independent evidence.
