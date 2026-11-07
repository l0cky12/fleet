# Vault Pattern Survey

Concrete commands for surveying the Obsidian vault frontmatter, tags, statuses, templates, and folder structure before drawing conclusions about the user's note-taking conventions.

## Frontmatter Key Frequency

Counts how often each YAML frontmatter field appears across all vault notes (excluding Templates and trash):

```bash
find . -name "*.md" -not -path "./Templates/*" -not -path "./.trash/*" \
  -exec sed -n '2,40p' {} + 2>/dev/null \
  | grep -E '^[a-z_-]+:' | cut -d: -f1 | sort | uniq -c | sort -rn
```

## Status Values and Frequency

Identify what statuses actually exist and how many notes use each:

```bash
find . -name "*.md" -exec grep -h '^status:' {} + 2>/dev/null \
  | sort | uniq -c | sort -rn
```

## Tag Frequency

Most-used tags (excludes Templates since they carry template-only tags):

```bash
find . -name "*.md" -not -path "./Templates/*" \
  -exec grep -h '^tags:' -A6 {} + 2>/dev/null \
  | grep -E '^  - ' | sort | uniq -c | sort -rn | head -25
```

## Template Discovery

List all existing templates:

```bash
ls ~/"My Vault/Templates/"
```

Read an existing template before modifying or replacing the pattern:

```bash
cat ~/"My Vault/Templates/Default Input Note.md"
```

## Folder Structure (count by top-level dir)

```bash
find . -name "*.md" | sed 's|^\./||; s|/.*||' | sort | uniq -c | sort -rn
```

## Use

Run these before:
- Recommending a new template or note format
- Designing an input note structure
- Auditing vault conventions
- Responding to "based on all my notes, what should X look like"

Run enough of them to establish the actual pattern, then base your advice on the numbers, not a single note.
