# Driving a Coding Agent (claude -p) to Scaffold a Whole Project

When the task is "generate this entire backend/app from a written spec" via a
coding-agent CLI in print mode, these operational rules make the run land green
(a real `pytest` pass) instead of a half-written tree. Learned building a FastAPI
backend with `claude -p`; applies to any print-mode coding agent.

## Do this, in order

1. **Pre-create the venv and install deps BEFORE the run.** The agent's own
   completion gate should be an import check
   (`.venv/bin/python -c "from app.main import app ..."`). That only passes if the
   packages are already installed. Point the agent at `.venv/bin/python`, not a bare
   `python` that doesn't exist (box is PEP 668 — venvs only).
2. **Pre-resolve versions and hand them to the agent to pin.** Install chosen deps,
   `pip freeze`, then put exact `pkg==ver` lines in the prompt. Otherwise the agent
   guesses and the later real `pip install -r requirements.txt` drifts from what you
   tested. This yields an accurate, tested requirements.txt in one shot.
3. **Split into focused sequential runs**, not one giant `--max-turns 60`. A single
   huge scaffold is both slowest and most likely to be killed partway. Prefer 3–4
   runs that reuse repo state: (a) core + db/models/schemas/security + main,
   (b) services, (c) routers, (d) tests + requirements + README.
4. **Run long generations in the background** (`terminal background=true`,
   `notify_on_complete=true`). A full scaffold easily exceeds the foreground 600s
   ceiling and dies mid-write. In background it completes; then check file count and
   run the import gate yourself.
5. **Close the loop yourself with the canonical gate, not the agent's word.**
   `rm -rf .venv && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
   && .venv/bin/python -m pytest -q`. Fix failures via a follow-up agent run or inline
   patches. Report the actual pytest tail + pass count + `pip freeze`.

## Verifying what the agent built

- If a generation run "timed out" or was killed, check which files exist before
  scripting a repair — agents persist most files up to the kill even on exit 124.
- Enumerate endpoints via OpenAPI, not `app.routes` (recent starlette wraps included
  sub-routers as opaque `_IncludedRouter` objects whose `.path` is `None`):
  `app.openapi()["paths"]`.
- Grep for a dependency you told it to avoid (e.g. `import requests`) to confirm it
  obeyed; confirm pinned deps have no `requests`/`passlib` when you required removal.

## Landmine to preempt in the prompt

A version you choose may be incompatible with a transitive (e.g. bcrypt>=5.0.0 vs
passlib 1.7.4 — passlib 1.7.4 reads `bcrypt.__about__.__version__` which bcrypt
removed in 4.1+, so hashing silently breaks). Coding agents default to
"passlib[bcrypt]"; explicitly direct the agent in the prompt to use `bcrypt`
directly, or the generated code passes imports but fails at runtime hashing a real
password. (See `fastapi-testing` skill for the code + pitfalls.)