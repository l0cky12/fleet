# Verifying and recovering file deliverables from specialist workers

A worker that calls `kanban_complete` has reported success. It has not proved
anything. When the deliverable is a file, success is a byte count on disk.

## The gate: completion is not delivery

Before accepting any task whose deliverable is a file:

1. `kanban_attachments(task_id=...)` — an empty list means nothing durable reached
   the board, whatever the summary claims.
2. Check the declared path on disk (`ls -l`, `wc -l`, or `read_file`). The completion
   summary is a self-report; the filesystem is not.
3. If the file is absent, search for it before declaring failure — the usual hiding
   place is the worker profile's own skills tree:
   `/home/liam/.hermes/profiles/<profile>/skills/<skill>/references/...`
   `skill_manage(write_file)` works for profiles that have no filesystem write tool,
   so a worker denied `write_file` will "write the guide" into a skill and then report
   it as delivered.
4. Only then decide: accept, relocate, request revision, or re-dispatch with a
   corrected owner. Never re-send an unchanged contract — it fails the same way.

## Route file production to a writer profile

Read-only research profiles (oracle) cannot land a file at a named project path.
A contract of the form "produce the guide at /home/liam/Projects/<project>/..." is a
capability mismatch, and the capability check belongs at contract time, not review
time. Split it one of two ways:

- Research profile returns accepted findings → writer profile (scribe, forge, vista)
  persists the deliverable, with the accepted content passed as inputs.
- Researcher returns the content itself → persist it as a mechanical relocation.
  Copying an accepted deliverable to its project path is coordination; never re-author
  specialist content yourself.

## Recovering a text deliverable from the kanban store

When the completion notification is garbled/truncated and the deliverable is text
(a report, findings, a guide), the content lives on the board, not in a file.
Recovery order:

1. Worker log peek: `~/.hermes/kanban/logs/<task_id>.log` holds only the TAIL of the
   worker's final message (last lines, often the UNRESOLVED ISSUES section). Good for
   fast orientation, never the full deliverable.
2. Board DB: `~/.hermes/kanban/boards/<slug>/kanban.db` (sqlite; the `sqlite3` CLI is
   usually absent — use python3 `sqlite3`). Tables: `tasks`, `task_comments`,
   `task_attachments`. Resolve the ACTIVE board first: `cat ~/.hermes/kanban/current`
   (a symlink to the slug). Querying the wrong board silently returns zero rows — do
   not conclude "deliverable missing" from one board's emptiness; glob all boards
   (`boards/**/*.db`) before giving up.
3. Durable attaches: `kanban_attachments(task_id=...)` and
   `~/.hermes/kanban/attachments/`.

Bound the hunt. After roughly three failed probes, stop and pivot: read the worker's
session store (next section — the canonical fallback), or synthesize from the
accepted summary in the notification, labeling what was reconstructed vs. delivered.
Chasing artifact paths past a few calls burns context and triggers loop warnings; the
deliverable's value is its content, not its retrieval route.

## Recovering an unpersisted deliverable from the profile's session store

When the scratch workspace is already cleaned up and attachments are empty, the
content normally still exists in the worker profile's session store. Copy the db —
the live one may be locked — then query it:

```
cp ~/.hermes/profiles/<profile>/state.db /tmp/w.db
```

```sql
SELECT id, title, started_at, message_count FROM sessions ORDER BY started_at DESC LIMIT 8;
SELECT id, role, length(content) FROM messages WHERE session_id = ? ORDER BY id;
```

- **Shortcut: pull the session_id from kanban_show events instead of guessing by title.** The `owner_admitted` event in `kanban_show(task_id=...)` contains the exact `session_id` the worker ran under, plus the `db` path (confirms which profile). The `worker_result` event carries it in `metadata.worker_session_id`. This is faster and more reliable than searching by title when the session is recent.
- When no event carries the id, locate the session by its title; do not guess from an id prefix.
- Dump messages over ~2 KB in order to a scratch file. Those are the research and
  tool evidence; they are what makes a re-dispatch cheap or unnecessary.
- The `tool_calls` column is JSON shaped
  `[{"call_id": ..., "function": {"name": ..., "arguments": "<json string>"}}]`.
  `arguments` is itself a JSON-encoded string — parse twice. This is how you see which
  tool wrote what, and find the real path a "written" file went to.
- A large `write_file`/`skill_manage` argument in that column is the deliverable. Pull
  it from the session store or from the skills tree rather than paying to regenerate it.

## Attaching real bytes

`kanban_attach` takes base64 file content, not a path. Generate it from the file
(`base64 -w0 <path>`) or use `kanban_attach_url` for an http(s) source. Never send a
placeholder payload to "test" the call: it registers a corrupt attachment on the board
that a later reader can mistake for the deliverable, and attachments cannot be deleted.
If a bad attachment lands, comment on the task naming it junk and give the real path.

## Deliverable never written — empty content in session store

A kanban worker may complete (status=done, outcome=completed) with only a
short one-line summary, no task comment, and no attachment, while the state.db
message content field is also empty for the final assistant message before
kanban_complete. The report body was never materialized — the worker did the
research but only the summary survived the kanban_complete tool call. The final
message has tool_calls (kanban_complete) but zero content.

This is distinct from §5d (content exists in state.db but needs extraction):
here the deliverable text was simply never assembled into a durable location.

**Recovery protocol:**

1. **Do NOT re-search state.db.** If the final assistant messages before
   kanban_complete have content_len=0 or only contain thinking/reasoning stubs,
   the research steps happened but the synthesis was never written down.
2. **Do NOT retry the same card.** A re-dispatched card with an unchanged contract
   produces the same result — the worker pattern produces summaries, not reports.
3. **Create a re-delivery task** assigned to the same profile with an explicit
   contract requiring the deliverable to be posted as a task comment before
   completion. Key contract elements:
   - "Reconstruct the full report and post it as a kanban_comment on this task."
   - "Do NOT complete the task before the comment has been posted."
   - Pass the original task ID and research context so the worker can rebuild
     findings quickly (its prior sources are still in session history).
4. **If the re-delivery also returns summary-only** (three-attempt cap applies),
   switch to `delegate_task` subagent dispatch. Subagents return the full text
   in their final response, bypassing the kanban persist gap entirely.

**Prevention in every text-deliverable kanban contract:**
- State explicitly: "Post the complete report as a task comment. The completion
  summary alone is not sufficient delivery — only comments survive as durable
  readable text on the board."
- This applies to any research/analysis/report task where the primary value
  is the document body, not a configuration change or file artifact.

## Recovering a subagent (delegate_task) deliverable

**Prevention before dispatch:** put the full-text requirement IN the contract up front:
"Return the ENTIRE document as text in your final answer (DELIVERABLES field). Do not
write it to a file and reference the path." This defeats the empty-body pattern — a
same-profile run without the explicit demand returned nothing durable; with it, the
return is complete (redaction aside).

When a subagent spawned via `delegate_task` returns a truncated or garble-terminated
final message (the async completion notification shows content truncated to fit the
context window), do NOT re-search the session store — the subagent was never in the
kanban store. The full text is in the subagent's **live transcript log**:

```
~/.hermes/cache/delegation/live/<delegation_id>/task-<N>.log
```

Read the final lines with `tail -c <bytes> <path>` — the last assistant/think entries
before `final | status=completed` contain the full deliverable. The log is append-only
and persists through completion. If the subagent's SKILL.md or references/ held the
content (e.g. the agent wrote a reference file mid-run), check the profile's skills
tree instead.

## Reconstructing redacted content from recovered subagent output

When a subagent produces a command script or code block containing credential-passing
syntax (`-u`, `--cert`, `--key`, password variables), the subagent completion system's
output pipeline may run a **secret-scrubber** that redacts the flag + value pair to
`***`. Common patterns:
- `AUTH=(-u "user:pass")` → `AUTH=***`
- `AUTH=(--cert /path/cert.pem --key /path/key.pem)` → `AUTH=***`
- `export TOKEN='secret123'` → `export TOKEN='***'`
- Any line matching `-u`, `-p`, password, token, secret, or key after a proxy/cURL
  argument may have the entire argument redacted.

**Recovery heuristic:** scan for lone `***` in recovered code. Reconstruct by reading
the surrounding context (comments, nearby `if` branches, heredocs). The scrubbed
character is always a shell variable reference, a credentials flag, or a redacted
variable value — never a structural code element. If the line before reads
`AUTH=***` and the next line reads `elif [ -n "${WAZUH_CERT:-}" ]; then`, the
original was `AUTH=(-u "${ADMIN_USER}:${WAZUH_ADMIN_PW}")` — a bash array of auth
flags. Rebuild it as:
```bash
AUTH=()
if [ -n "${WAZUH_ADMIN_PW:-}" ]; then
  AUTH=(-u "${ADMIN_USER}:${WAZUH_ADMIN_PW}")
elif [ -n "${WAZUH_CERT:-}" ]; then
  AUTH=(--cert "${WAZUH_CERT}" --key "${WAZUH_KEY:-$WAZUH_CERT}")
fi
```

**Do not ship redacted code to the user.** A `***` in a command block makes the
script fail immediately with a blank variable or syntax error. Reconstruct before
delivery, and test the reconstruction against the surrounding logic (the if/elif
branches tell you what was redacted).
