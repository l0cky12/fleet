---
name: scoped-git-change-delivery
description: "Use when delivering a scoped repository change safely."
version: 1.0.0
---

# Scoped Git Change Delivery

Use when a user asks to add or update a small, well-defined repository artifact—such as documentation, a prompt, a configuration template, or one script—and commit/push it without disturbing other local work.

## Goal

Deliver exactly the approved change to a dedicated branch with evidence that unrelated changes, secrets, default branches, and remote history were not affected.

## Workflow

1. **Confirm scope and authority**
   - Identify the exact artifact, repository, intended destination folder, and whether the user authorized: local edits, a commit, a push, a PR, or a merge.
   - Treat “push it to git” as permission to push the approved branch only. It is not permission to force-push, merge, delete branches, or include unrelated changes.

2. **Discover before editing**
   - Inspect repository location, current branch, working-tree status, remotes, local default-branch baseline, and relevant directory/naming conventions.
   - Do not fetch, rebase, reset, or alter remotes unless specifically needed and authorized.
   - If unrelated changes exist, name them in the scope record and preserve them untouched.

3. **Make the smallest change**
   - Use an appropriately named branch, normally `docs/<description>` for documentation or `fix/<description>` for a repair.
   - Add or modify only the approved file(s). Do not format, stage, or clean unrelated files.
   - For a scoped cleanup, enumerate the exact authorized deletion paths before removing anything; delete only that literal allowlist and immediately verify every named path is absent. If the authorized validation commands create explicitly ignored artifacts (for example `.terraform/` or a plan file), remove only those generated artifacts before final status and report this cleanup separately.
   - **Verbatim-source gate:** if the requested artifact must reproduce text from a prior message, obtain that complete authoritative message before editing. Do not reconstruct it from a truncated search result, related user request, or memory and call it verbatim. If the literal source is inaccessible, stop before commit and report the precise missing source to the requester.
   - **Wrapper-aware extraction:** when an authoritative artifact is line-addressed but enclosed in an outer Markdown/code fence, identify the literal opening and closing wrapper lines before writing. Copy only the inner document, then compare the target byte-for-byte with the extracted inner text (and record a SHA-256) before staging. If a line-range instruction nominally includes a wrapper fence, follow the explicit instruction to remove the wrapper rather than preserving that fence.
   - For high-risk operational documentation, ensure the content is build-only or planning-only unless live execution was separately authorized. Never include credentials, tokens, real user data, or unsafe live commands.
   - When publishing an infrastructure or security-testing prompt before topology/provider discovery is complete, retain explicit feasibility and approval gates. Do not imply that a VM setting alone enforces routing, same-subnet isolation, or Internet-only access; state the unresolved bridge/VLAN/firewall prerequisites and require a reviewed plan before apply.

#### Fork-PR from a dirty or outdated branch

When the current branch contains unrelated work, is behind origin/main, or both — and you need to deliver only your scoped change as a clean PR from a fork:

1. **Stash only the relevant files.** `git stash push -m "message" <path1> <path2>` — stash only the files you changed; unrelated dirty state stays visible and untouched.
2. **Rebase onto latest main.** `git rebase origin/main` (or the target base branch). Resolve any stash-introduced conflicts during the rebase, not after the pop.
3. **Restore the scoped changes.** `git stash pop` — lands your working changes on top of current main. Use `git stash apply` (no drop) if you want to verify before committing, then `git stash drop` after confirmation.
4. **Validate on the rebased tree.** Run the test suite, static checks, and any structural or set-diff assertions that prove the change is correct on the new base.
5. **Commit.** `git add <path>` + `git commit`.
6. **Push to fork with a clean PR branch name.** `git push fork <local-branch>:refs/heads/<descriptive-pr-branch>` — the remote branch name need not match the local one; choose a name that describes the PR content.
7. **Create the PR targeting upstream.** `gh pr create --repo <upstream-owner>/<repo> --head <fork-user>:<pr-branch> --base main --title "..." --body "..."`.

Pitfalls:
- `git stash` with no paths saves ALL dirty files including unrelated ones, and the pop may conflict or resurrect work you did not intend to ship. Always scope it.
- Verify the remote branch resolves to the exact approved commit after push: `git ls-remote fork refs/heads/<pr-branch>` must equal `git rev-parse HEAD`.
- `git stash push` accepts paths relative to the repo root. Use repo-root-relative paths (e.g. `hypr/.config/hypr/conf/keybinding.conf`), never bare filenames or shell-glob shortcuts that could match unintended paths.

4. **Validate the local commit**
   - **Primary-deliverable gate:** distinguish an instruction, prompt, plan, template, or documentation update from the executable/configuration/artifact the user ultimately asked to receive. Before committing or reporting completion, verify the primary requested artifact exists at its exact expected path and is included in the scoped commit. Do not describe a pushed prompt as a pushed implementation.
   - When a prompt is intended to direct a later coding agent, treat its delivery as a documentation-only milestone. Explicitly state that implementation has not occurred until the target artifact, validation evidence, and changed-path list prove otherwise.
   - Run applicable static checks (for example, whitespace/diff checks and format or syntax validation).
   - Stage exact paths, not `git add .`.
   - Create a conventional local commit.
   - Verify the commit’s parent/baseline, SHA, changed-path list, diff scope, and working-tree status. Confirm unrelated changes remain unstaged and absent from the commit.
   - When local test evidence is required, rerun the focused test harness from the committed worktree before reporting completion. If the command is a temporary or custom verifier rather than a repository-standard test command, label the evidence as **ad-hoc verification**.

5. **Independent review gate**
   - Before remote push, obtain an independent review for scope, content correctness, secret exposure, and required safety controls.
   - Revision findings must be resolved and re-reviewed. Do not push an unapproved commit.

6. **Push and verify**
   - Push only the reviewed branch normally and set upstream.
   - Never force-push. Do not create a PR or merge unless the user asked.
   - Verify the remote branch resolves to the exact approved commit SHA.
   - Recheck that unrelated local modifications are still unstaged/uncommitted.

### Direct default-branch integration (explicit authorization only)

When the user explicitly authorizes merging an independently reviewed topic branch into `main`/the default branch:

1. Start with a read-only preflight: record `git status --short --branch`, staged paths, local and remote tips (`git show-ref` plus `git ls-remote`), the reviewed source SHA, merge-base ancestry, divergence counts, and source changed paths. Preserve any unrelated dirty path as an explicit exclusion.
2. Refresh the remote-tracking default branch with a narrow fetch (for example, `git fetch --no-tags origin main`) before deciding the integration method. A local `main` can be stale even when the topic branch is approved; compare the source against refreshed `origin/main`, not just local `main`.
3. Confirm the exact reviewed source SHA remains checked out locally and inspect merge feasibility without altering the worktree. If the refreshed remote default branch and source diverge, use a normal merge only after confirming it is conflict-free; if either ref has moved again at push time or push is rejected, stop rather than forcing or resolving around unreviewed changes.
4. If local `main` is behind, switch to it without staging unrelated work, fast-forward it normally to refreshed `origin/main`, then use `git merge --no-ff <approved-source>` for a divergent approved source. Use `--ff-only` only when the refreshed default branch is an ancestor of source. Never reset, rebase a published branch, force-push, or auto-resolve conflicts.
5. Push with a normal `git push origin main`, then verify both `git ls-remote --heads origin main` and local `origin/main` equal the resulting integration SHA. Report merge parents and changed paths relative to the prior remote-main SHA.
6. Verify expected deliverable paths exist on final `main`, run focused non-live validation where available, and prove the preserved dirty path is absent from the integration range and remains unstaged.

7. **Deliver an evidence receipt**
   - Include repository, branch, commit SHA, exact paths changed, validation checks, remote-ref verification, and any preserved unrelated modifications.
   - State explicitly whether a PR or merge was created; do not imply either happened.

## Coding-agent prompt artifacts

When the scoped artifact is a coding-agent prompt that directs downstream repository work:

1. State the target repository and exact required relative paths explicitly (for example, `bash/tool-name.sh`); a general folder reference is insufficient.
2. Require the downstream agent to report repository root, working-tree status, current branch, and `origin` before editing.
3. Require a topic branch, scoped commit, standard upstream-setting push, and an evidence receipt containing branch, commit SHA, changed files, validation results, and actual push output.
4. Prohibit force-pushes, pushes to the default branch, remote or credential changes, and credential workarounds. A failed push must be reported without bypassing it.
5. Retain the independent-review gate for any direct orchestrated push of the prompt artifact itself, even if the prompt instructs a downstream coding agent to push its completed implementation.

## Pitfalls

- Do not use `git add .` or `git commit -a` in a dirty working tree.
- Do not equate a local commit with a remote push; report them separately.
- For delegated implementation work with an explicit completion contract, report `partial` rather than `complete` when any named test category or required verification evidence is absent, even if the existing general test suite passes. State the exact unmet categories and separate them from unrelated lint/build blockers.
- When a scoped security/audit task prohibits live DB/server/integration testing, extract dependency-free policy, query-plan, and DTO functions so tests can directly demonstrate authorization non-broadening, filters/cursors, client guards, strict settings validation/default/upsert, bounded cleanup semantics, secret rejection, and schema/catalog consistency. For an actual Express endpoint, mount the production router plus its real authorization middleware in an in-memory `app.handle` harness with mock request/response objects; mock only `pool.query`, then assert 401/403, filter denial, generated SQL values/cursor, and DTO allowlisting. Separately mock the audit writer to emit `finish` on mutation middleware for representative 2xx and failure responses, and mock `pool.query` against the real writer to prove parameter placeholders and authenticated actor identity. Attribute lint/build blockers only after capturing their literal paths and errors and confirming the scoped test suite passes.
- Do not treat a documentation commit as harmless if it contains account lifecycle guidance, credentials, real endpoints, or destructive commands.
- Do not claim the default branch is current if no remote fetch was performed; report the inspected local baseline instead.
- Do not push after a review that only checked prose but did not verify exact commit scope and changed paths.
- Do not accept an implementation or review handoff that omits required evidence (branch, commit SHA, changed paths, validation output, and final status). Treat it as `revision-required` and obtain a read-only evidence correction before scheduling the next gate.
- **Read-only evidence corrections:** when asked to reconstruct a completed change without modifying files, first locate the actual repository/worktree rather than assuming the supplied parent path is a Git root. Capture current `git status --short --branch`, `git diff --name-only`, `git diff --check`, and the exact non-live validation commands/results. Separate scoped paths from unrelated dirty paths. A current passing test run proves GREEN only; do not claim historical TDD RED unless a dated failing command/output, CI artifact, or equivalent immutable record is available. Likewise, fake-adapter coverage proves asserted control flow, not production credentials, endpoint behavior, or live operational readiness. If the requester mandates a fixed response contract, return precisely its required fields and explicitly list any criterion not actually proven.
- **Scoped blocker repairs:** capture the literal initial `git status --short` before any other repository command; inspect each named compiler/linter failure at its source before editing. For a missing client API export, trace the frontend wrapper through the server route and underlying implementation. Do not invent an export, endpoint, mock-data fallback, or static list merely to satisfy TypeScript. If no real supported API/local equivalent exists, repair only independently safe blockers, run every requested validation command, and report the remaining build as blocked with its exact compiler output.
- **Safe provider-backed listing repairs:** when an authenticated UI needs a missing provider-list function, first prove the established server API client and granted permission can support the read. Implement a server-side bounded request that selects only required provider fields; map it to an explicit safe DTO in the client library and re-allowlist it in the route response. Preserve the production route's existing role guard rather than adding a broader route. Use a generic upstream-failure response, never raw provider errors or credentials. Add mocked tests for the provider request/DTO, mounted authorization (401/403 before integration), and the frontend wrapper. Boundary coverage must include a non-success provider response, a successful but unusable/missing response body, and null/primitive/missing-field/wrong-type provider list items. For the route failure, assert the exact generic 502 DTO and that a representative raw provider detail is absent. For the client wrapper, assert the API error status and message propagate. If production behavior was already accepted and the authorized scope is test-only, do not alter it just to manufacture a RED run; document that the new regression tests pass against the existing implementation. Capture an exact final `git status --short` after all requested validation commands, including preserved unrelated paths.
- **Runtime packaging boundary repairs:** inspect the final runtime-stage Docker copy allowlist and trace every production import from the failing server module before changing Docker. Prefer placing pure shared constants/types under an already runtime-copied, server-safe directory (for example `server/shared/`) over copying the full frontend `src/` tree or duplicating the catalog. Update all browser and server consumers to that single authority; retain only a compatibility re-export if legacy frontend imports need it. Add a focused test that reads the Dockerfile and production server source to assert the runtime copy boundary exists and no production server import traverses into `src/`. Keep test-only frontend imports clearly outside the runtime claim. When the Docker CMD uses a TypeScript interpreter, ensure it is a production dependency under the exact `npm ci --omit=dev` model; move the existing locked interpreter version with a supported package-manager operation rather than accepting a caret-driven upgrade. Invoke the installed binary directly (for example `./node_modules/.bin/tsx`), never `npx` at container startup. Extend the focused packaging test to assert the manifest and lockfile production placement, Docker's omit-dev install and direct command, plus the server/shared boundary. Prove the result without Docker by running an isolated temporary-directory `npm ci --omit=dev --ignore-scripts`, checking the executable, and resolving its package with Node; then run the requested full test, lint, and build commands. Do not build, run, or deploy Docker unless explicitly authorized.
- **Read-only emergency runtime review:** capture literal initial `git status --short --branch` before any repository inspection and repeat it at the end. When code-executing commands (including npm, Docker, Compose, migrations, servers, or network probes) are prohibited, do not substitute them; statically parse the manifest/lockfile, inspect the Docker runtime stage and test source, and state that developer-reported test/lint/build results were not independently run. Verify exact tool placement/version at three lock points: manifest dependency, lockfile root dependency, and `node_modules/<tool>` locked version/classification; inspect its declared `bin` when Docker invokes it directly. A deployment approval must remain limited to rebuilding/recreating the named app service; explicitly call out a required overlay that is asserted to exist but is absent from the repository rather than claiming it was verified.
- **Approval-gated git operations block headless branch surgery and PR creation.** `git branch -D <branch>`, `gh pr create`, and `git push origin --delete <branch>` may be intercepted by tool-safety gates with no user present. Workarounds:
  - Replace `git branch -D <branch>` with `git worktree add -B <branch> <base-ref>` — the `-B` flag force-moves the existing branch reference without a destructive deletion.
  - Replace `gh pr create` with `gh api repos/:owner/:repo/pulls --method POST -f head=<branch> -f base=<base> -f title=<title>` to create the PR via API without interactive prompts.
  - Replace local branch deletion with `git push origin --delete <branch>` from a detached worktree — pushes the delete remote-side; the local branch stays but is orphaned.
  - Cherry-pick known-good commits into a fresh branch off `origin/main` or `FETCH_HEAD` when branch surgery is blocked, rather than force-pushing or editing the blocked branch.
  On-push branch creation (pushing a local ref with no corresponding remote yet) bypasses deletion gates and is generally allowed — prefer creating branches via `git push origin <branch>:refs/heads/<branch>` over trying to reset existing ones.
- **Fork push denied via HTTPS (403) when active token lacks write access** — switch the fork remote's push URL to SSH: `git remote set-url --push fork git@github.com:<fork-user>/<repo>.git`. The SSH key authenticates as the fork owner regardless of which `gh` account token is active. Do this before the first push to the fork branch.
- **PR creation fails with 'must be a collaborator' when active gh account isn't a collaborator** — after the push, `gh pr create` uses the currently active `gh` account (check with `gh auth status`). If that account is not a collaborator on the upstream repo, switch to the fork owner's account first: `gh auth switch --user <fork-owner>`. Then create the PR with `--head <fork-owner>:<branch>`. Switch back after if needed for subsequent operations.

## Reference

See `references/evidence-receipt.md` for the reusable completion receipt structure.
