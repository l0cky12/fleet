---
name: what-did-i-get-done
description: "Summarize a person's commits in a date range."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/what-did-i-get-done (MIT), © 2026 Cursor and Michael Denyer. -->

Confirm the repos, the person, and the dates. Default to the current repo and the owner. Turn the window into real dates ("last 3 days" becomes `2026-11-30` to `2026-12-03`) and put them in the answer. For "all my work", list the repos under `~/Projects` that have commits in the range, then check each.

Start from pull requests, not author emails. The owner's commits land under more than one identity: agents commit as the local git user, and GitHub squash merges use the account's noreply address. A filter on one email misses work. Check with `git log --since=<date> --format='%an <%ae>' | sort | uniq -c`.

1. Shipped: `gh pr list --repo <owner/repo> --state merged --author @me --search "merged:>=<date>"`. For repos without PRs, use `git log origin/<default> --since=<date> --first-parent --no-merges`.
2. In progress: open PRs, and branches with recent commits not yet in `origin/<default>`. Skip uncommitted changes, branch-sync merges, and `[bot]` commits unless the owner asks.
3. Read each PR's title, description, and diff. Describe what changed in plain functional words. Do not guess motive. Leave out cosmetic-only changes.

Reply with one short summary for a status update, the date range, and 2 to 5 bullets for the major changes, each with its PR link. Put shipped and in-progress work under separate lines. Say what you could not verify, such as a repo you could not read or work with no commit history. Keep student names, grades, IEP or 504 details, health details, and family contact info out of the summary. Describe school systems by what the change does.
