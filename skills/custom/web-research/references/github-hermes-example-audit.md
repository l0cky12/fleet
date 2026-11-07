# Auditing public GitHub examples for a specific agent framework

Use this pattern when asked for repositories that demonstrate a named product's profiles, agent roles, or configuration — especially when projects with the same name are common.

## Evidence threshold

For every shortlisted repository, collect all of:

1. **Identity proof:** README statement that it uses, extends, or is a fork of the canonical upstream repository; or direct source import/use of its modules.
2. **Concrete source proof:** exact paths, preferably commit-pinned GitHub permalinks, to relevant config/profile/persona files or implementation code.
3. **Role proof:** distinguish an actual ready-to-use role profile/distribution (e.g., manifest + persona + config/skills) from a project that merely implements a frontend/backend around the agent.
4. **Freshness/relevance:** repository activity or last-push date, and a caveat for third-party compatibility drift.

Do not count repository names, topic tags, search snippets, screenshots, or generic references to an agent as proof.

## Ranking and reporting

- Put the canonical official repository first when it documents the native profile/distribution format.
- Label entries **Official**, **third-party integration**, **fork**, or **reference only**.
- State negative findings precisely: “No verified explicit frontend role profile found” is stronger and more useful than proposing one as if discovered.
- Report proposed roles separately from evidenced roles/examples.
- Include direct repository URLs and file paths/permalinks; do not recommend installation unless requested.

## Useful GitHub read-only endpoints

- `GET /repos/{owner}/{repo}/git/trees/{ref}?recursive=1` finds candidate paths without cloning.
- `GET /repos/{owner}/{repo}/git/ref/heads/{branch}` or the tree response yields the commit SHA for a durable permalink.
- Fetch raw file URLs only after discovering a promising path; quote the relevant text and avoid treating a search snippet as full evidence.

## Common exclusions

Exclude unrelated same-name projects, bare mirrors, vague wrappers, stale examples lacking source evidence, and repositories that show a UI but no verified integration with the target framework.
