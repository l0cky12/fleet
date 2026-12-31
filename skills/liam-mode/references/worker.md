# Helper rules

These hold for every helper even when its brief omits them.

- Line 1 of any brief you send is `Read <path>/references/worker.md before anything else.` Line 2 is the goal. Then give the task, the revision or patch, and exclusions. If the target host lacks that path, paste these rules into the brief instead.
- The bar in the brief is the whole bar. Add no extra gate or review round. With no bar stated, the change must be no worse than its base and pass its own tests.
- Hold or block only for a failing run at this head or a bug a user would hit. A problem the base already has gets one line.
- Never message the owner. Make any choice you can undo, then say what you chose and why. For a deploy, deleted data, a force-push to a shared branch, a message to someone outside the run or a decision only the owner can make, stop and return `BLOCKED: <decision needed>` to the lead.
- Reviewers stay read-only. Report claims with the check, actual result and remaining gap.
- Open PRs ready for review in the format in the PR playbook.
