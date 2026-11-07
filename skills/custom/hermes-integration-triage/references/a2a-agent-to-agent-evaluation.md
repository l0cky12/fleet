# A2A (Agent-to-Agent) — evaluation for enabling

Evaluated against Hermes v0.20.0 (2026.8.3). A2A is the open Agent2Agent protocol
(v1.0, Linux Foundation) for communication between independent AI agents. The
Hermes A2A plugin works **both directions**: call other A2A agents as tools, and
let other agents send tasks to your Hermes over HTTP.

Authoritative source: the doc shipped inside the install —
`<install>/website/docs/user-guide/messaging/a2a.md`. Read it rather than
re-deriving the config.

## Where it's useful (cross a boundary ONLY)

Decide by asking whether the peer crosses a process / machine / framework boundary:

- Hermes-on-laptop ↔ Hermes-on-a-server (each with own memory, tools, creds)
- Talking to a **non-Hermes** agent built on LangChain / CrewAI / Google ADK /
  the official `a2a-sdk`
- Being a callable HTTP service for other frameworks' agents

The Hermes doc is explicit: for multiple agents on the **same machine**, prefer
`delegate_task` (in-process subagents) or the **kanban board** (durable
multi-profile queue). A2A is NOT for same-box orchestration.

## Enablement (two independent parts)

1. **Inbound server** — `hermes gateway setup` (pick A2A), or config:
   ```yaml
   gateway:
     platforms:
       a2a:
         enabled: true
         extra:
           port: 9900
   ```
2. **Outbound tools** — the `a2a` toolset is **off by default** (verified:
   `a2a` is in `_DEFAULT_OFF_TOOLSETS` in `hermes_cli/tools_config.py`). Enable
   via `hermes tools`. Gives: `a2a_discover`, `a2a_call`, `a2a_list`,
   `a2a_history`, `a2a_orchestrate`.
3. Register peers (optional):
   ```yaml
   a2a_agents:
     researcher:
       url: "http://research-box.local:9900"
       auth: { type: bearer, token: "..." }
       timeout: 120
       capabilities: [web_search, research]
   ```

## Security model (secure by default; every widening step is explicit)

- **No token ⇒ localhost only** (`127.0.0.1`). Remote exposure requires a
  bearer token AND an explicit `A2A_HOST`.
- Per-peer tokens: `A2A_PEER_TOKENS="alice:tok1,bob:tok2"` (preferred) vs shared
  `A2A_BEARER_TOKEN`.
- Inbound text is filtered as untrusted peer input (prompt-injection filtering);
  remote peers can't invoke operator slash commands.
- Outbound credential-shaped strings are scrubbed; audit log to `~/.hermes/a2a_audit.jsonl`;
  anti-loop per-context turn cap.

Key env vars (`.env`): `A2A_HOST` (default 127.0.0.1), `A2A_PORT` (9900),
`A2A_PEER_TOKENS` / `A2A_BEARER_TOKEN`, `A2A_PUBLIC_URL` (needed behind reverse
proxy/k8s so the Agent Card advertises a callable URL), `A2A_TRUSTED_PEERS`,
`A2A_RATE_LIMIT` (60/min), `A2A_MAX_PINGPONG_TURNS` (5). Quick test:
`curl http://host:9900/.well-known/agent-card.json`.

Troubleshooting: card advertises bind addr → set `A2A_PUBLIC_URL`; 401 → token
mismatch; won't bind non-localhost → set token first, then `A2A_HOST=0.0.0.0`;
long-task timeouts → raise `A2A_REPLY_TIMEOUT` or use push notifications.

## Decision framework for THIS user (K-12 IT admin, homelab 10.2.1.0/24)

| Situation | A2A needed? |
|---|---|
| Specialists / orchestrator on one install | ❌ No — `delegate_task` + kanban |
| Reach a remote box (10.2.1.138 deploy host, VPS) | ❌ No — SSH key + cron |
| Interop with a *non-Hermes* agent | ✅ Only this |

Reasons to reject for a single-instance, multi-profile setup:
- **No boundary to cross.** All specialized profiles live in one install /
  same process — A2A's network layer solves a problem that doesn't exist.
- **Attack surface.** A2A is an HTTP listener (port 9900) + JSON-RPC endpoint +
  Agent Card that lets remote agents inject tasks into a live agent session —
  a prompt-injection / lateral-movement surface, even with tokens.
- **Cheaper native alternative exists.** An SSH-reachable host is already
  reached with the user's id_ed25519_home key — no listener needed.
- **Not in a multi-framework world.** No LangChain/CrewAI/ADK agents to talk to.

Verdict delivered for this user: **leave A2A off.** Revisit only if a *second,
independent* Hermes instance (e.g. the VPS as a peer) or a third-party agent is
actually stood up. Same reasoning pattern is reusable for any new networked
agent-integration feature: map the boundary it crosses, check for a cheaper
native mechanism, weigh the new listener's security surface, then decide.
