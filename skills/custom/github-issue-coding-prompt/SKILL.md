---
name: github-issue-coding-prompt
description: Use when drafting coding-agent prompts from GitHub issues.
---

# GitHub Issue Coding Prompt

Generate structured, self-contained implementation prompts for external coding agents (Claude Code, Codex, T3 Code, Hermes subagents) from GitHub issues, bug reports, or feature specs.

## When to Use

- The user provides a GitHub issue URL, repo issues list, or feature description and asks for a coding prompt.
- Generating self-contained implementation instructions that end in local verification and opening a Pull Request.
- Preparing prompts for autonomous batch runs across an issue backlog.

## Workflow

### 1. Mode Detection

- **Single-Issue Mode:** If given one issue URL or feature description, generate one comprehensive prompt block.
- **Batch Backlog Mode:** If given a repository URL or issue list:
  1. Inspect merged pull requests and closed issues first (via `gh pr list --state all`, `gh issue list --state all`) to filter out already-completed tasks.
  2. Identify dependencies and rank remaining open issues.
  3. Output a dedicated, self-contained prompt for each open issue consecutively.

### 2. Pre-Prompt Discovery

Before drafting, inspect the target repository (or issue body) for:
- Repository name and primary branch base.
- Relevant files, routes, components, or API endpoints.
- Verification commands (package manager, test runner, build/typecheck script).
- Repo-specific guidelines (`AGENTS.md`, `README.md`, or `CONTRIBUTING.md`).

### 3. Prompt Template (8 Sections)

Every generated prompt must follow this exact 8-section layout:

```markdown
# Task: <Issue Title or Feature Summary>

## 1. Context & Repository Orientation
- Target Repo: <owner/repo>
- Branch Base: <main/dev> (Feature Branch: <feat/... or fix/...>)
- Issue Reference: <Issue URL or #ID>
- Read First: <AGENTS.md, documentation, key architectural files to check before coding>

## 2. Objective
<1-2 sentences stating the precise technical goal to accomplish.>

## 3. Problem & Context
<Clear description of the current broken behavior, missing affordance, or user pain point.>

## 4. Inspection Targets
<Specific files, handlers, components, routes, or schema definitions to inspect first.>

## 5. Possible Solutions & Solution Comparison Rule
- **Reference Solution 1:** <Primary proposed fix or implementation approach.>
- **Reference Solution 2:** <Alternative approach, if applicable.>

> **Solution Comparison Rule:**
> You are free to implement an alternative solution if you think it is better. However, you MUST compare your approach against the reference solutions and choose whichever is simpler, writes the least amount of code, avoids unnecessary abstractions, and cleanly fixes the root cause without side effects.

## 6. Expected Behavior
<Bulleted list of observable behavior once the change is implemented.>

## 7. Acceptance Criteria
- [ ] <Concrete, measurable pass/fail criterion 1>
- [ ] <Concrete, measurable pass/fail criterion 2>
- [ ] <Non-regression / boundary condition criterion>

## 8. Testing, Verification & PR Delivery
1. **Verification Commands:**
   - <Typecheck / Lint command: e.g. `npm run check` or `cargo check`>
   - <Unit / Integration test command: e.g. `npm test` or `pytest`>
   - <Build command: e.g. `npm run build`>
2. **Git & PR Delivery:**
   - Commit: `git commit -m "<conventional commit message>"`
   - PR: Open a Pull Request using `gh pr create` linking `<Issue #ID>` with summary and test evidence.
   - Frontend Rule: If any UI/frontend component was changed, capture running-app screenshots and attach them to the PR.
```

## Delivery Rules

- **Print in Chat:** Always print the finished prompt(s) directly in chat inside markdown code blocks for easy copy-pasting.
- **No Unrequested Files:** Do not save prompts to disk unless explicitly requested by the user.
- **Fully Self-Contained:** Repeat essential repo paths, rules, and commands in each prompt so the coding agent needs no outside conversation history.
