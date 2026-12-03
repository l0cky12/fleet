---
name: automate-me
description: "Turn the owner's repeated working habits into one -mode skill that every agent harness follows. Use when the owner says automate me, update my mode skill, or capture how I work."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/automate-me (MIT), © 2026 Lauren Tan and Michael Denyer. -->

This skill builds one `-mode` skill from the owner's working conventions. The result works in Claude Code, Codex, Grok, T3 Code and Hermes. Nothing here depends on one tool. Where a step says "ask", ask in chat. Where it says "helper", use your harness's helper if it has one.

The owner types fast and answers in a few words. Read a short answer as the full decision. Say what you are doing in a few words before any long step.

## 0. Check for an existing mode skill

Look for `skills/locky/*-mode/SKILL.md` in the fleet repo that matches the owner. Today that is `skills/locky/locky-mode/SKILL.md`. If one exists, ask whether to update it (the default) or start fresh. Starting fresh needs a reason from the owner first. Skip the question if the owner already said "update".

In update mode:
- Mine only history since the file's last commit: `git log -1 --format=%cI -- <path>`.
- Ask what changed or is missing, not what to capture from zero.
- Edit the file in place. Keep sections the owner has not contradicted. Revise sections with new evidence. Add a section only for a new rule.

## 1. Mine recent history

Read `references/history-sources.md` for where each harness keeps the owner's typed prompts. Before you read anything, tell the owner in one line which stores you will read. Asking for this skill is the go-ahead, so do not wait for a second yes. Run the extractor from this skill's folder. It reads only prompts the owner typed. It drops agent briefs, watcher pings, skill echoes and system reminders:

```
python3 -I <skill folder>/scripts/extract-prompts.py --out <new private dir> --since <date>
```

The extractor costs no tokens. Use a new folder outside any repo, for example under `/tmp`. Delete it when the skill is done. Do not open raw session files by hand. The extractor is the only reader of those stores. Everything stays on this machine. Do not send prompts to another service, provider or project. The owner works on more than one machine, so say which machines the digest covers.

Split `all-prompts.tsv` by date into two or three slices. Give each slice to a cheap reader, all at once. Use a same-harness helper on the budget tier in `../setup/references/models.md` if the harness has one. Otherwise read the slices yourself, one at a time. A helper gets only its slice file, never a raw store. Each reader returns a short list: the signal, the harness and date as evidence, and strong or weak. The `repeats` column counts how often the owner typed the same words, so a repeated correction is a strong signal. Check the signals in `references/signals.md`. Add others you see. Judge the final draft yourself, on the strongest model you have.

Cross-check before you trust a signal. A signal seen in two or more slices is strong. A lone signal is weak. Drop it unless the owner confirms it in step 2.

Keep names, grades, health details and family contact details out of every output. The extractor drops prompts with the obvious school-record terms and counts them. Skim what remains. Leave out anything personal you find there.

## 2. Ask the owner a few questions

Mining misses what has not come up yet. Ask at most two rounds, with four to six choices each. Allow several answers in a category round. Start broad, then ask about the areas the owner picked. End with one free-form question for anything missed. Do not ask twenty questions.

## 3. Route each finding to its home

Not every finding belongs in the mode skill. Put each one where it applies:
- A rule for every agent on every machine goes in `rules/AGENTS.md`. Propose the exact line and change that file only with the owner's ok.
- A rule for one repo goes in that repo's AGENTS.md.
- A rule for one skill goes in that skill's SKILL.md.
- The owner's style, approval and model habits go in the mode skill.
- An idea, bug or request becomes a GitHub issue, not a markdown file in the repo.

Group what is left into sections. Use the headings in `references/signals.md`, and only where the owner has a specific rule. Skip empty sections.

## 4. Draft the skill

Write the full draft in chat so the owner can read it. Keep it short. Put the trigger in the description. Keep the steps and a done check. Point to other skills and rules by path. Do not paste their text. Leave out model version numbers, tool names that only one harness has, and any student or family details.

Wait for the owner's ok. Do not write files before it.

## 5. Tighten the prose

Run the humanizer skill, then the unslop skill (`~/.agents/skills/unslop/SKILL.md`), on the draft. Cut hard. A mode skill is not a manual. Show the revised draft and take feedback. Expect more than one round.

## 6. Land it

Work in a worktree off `origin/main` on a new branch. Commit the change, open a PR, and follow the PR rules in `rules/AGENTS.md`. Merge only when the owner says to merge. After the merge, the owner runs `git pull` on each machine so the links pick up the change.

## Done check

Try the new skill on one representative task, on a copy or a test branch, never on live data. Show the real output to the owner. The skill is done when the owner says it sounds like them and it did not miss an obvious rule.

## Guardrails

- Do not overfit. A preference said once and later contradicted is noise. Require two or more instances.
- Do not be clever. Keep the text operational. No metaphors and no poetic prose for an agent reader.
- Reference, do not inline. Point to other skills and rules by path.
- Keep sections minimal. "Communicate clearly" is not a rule. "Short replies. Tables only when comparing options." is.
- Use neutral names. Write "the owner" or "the user", never a first name.
- Do not force symmetry. Skip a section that has no specific rule.
- Change nothing else. Do not stash, reset or edit other files without approval.

## When not to use

- The owner wants one task-specific skill, not working habits. Write a regular skill.
- The owner wants one narrow workflow, such as how to write commit messages. Write a regular skill.
- The rule applies to one repo. Put it in that repo's AGENTS.md.
