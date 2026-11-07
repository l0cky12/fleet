---
name: obsidian-operations
description: Diagnose Obsidian sync, auth, vault — not deploy or notes.
version: 1.0.0
metadata:
  hermes:
    tags: [obsidian, sync, troubleshooting, vault]
    related_skills: [vault-note-capture, docker-obsidian-web-desktop, local-knowledge-base]
---

# Obsidian Operations

Use when the user reports Obsidian app behavior issues — sync errors, login failures, vault won't open, plugins not loading — that are not about writing note content (use `vault-note-capture` for that) or deploying a new Obsidian Docker container (use `docker-obsidian-web-desktop` for that).

## User's Obsidian Environment

The user runs Obsidian in two contexts:

| Context | Vault path | Config path |
|---|---|---|
| **Local app** (desktop) | `/home/liam/My Vault` | `/home/liam/.config/obsidian/obsidian.json` |
| **Webtop container** (browser) | `/home/liam/Resource/docker-container/webtop/config/Obsidian/Vaults/My Vault` | `/home/liam/Resource/docker-container/webtop/config/.config/obsidian/obsidian.json` |

The webtop container is always-on at `/home/liam/Resource/docker-container/webtop/`. **Never stop/restart/delete this container** — it is a persistent user resource.

## Core Plugin: Sync

The user has the core `sync` plugin active on the local vault. The webtop container's vault copy does NOT have sync configured (no `sync` in its core-plugins.json). This means:
- Sync auth errors typically originate from the **local app** session, not the container
- The webtop vault is a separate copy or sync-free

When checking a sync issue, first confirm which app the user is seeing the error in before digging into configs.

## Procedure: Sync Auth Troubleshooting

Diagnose and resolve Obsidian Sync "Failed to authenticate: Access denied" errors.

### Step 1 — Narrow the source

Ask the user where they see the error — local app, webtop container, or another device. The answer determines which vault/config to inspect.

### Step 2 — Check which account is logged in

The app's logged-in email is visible in **Settings → About (Account section)**. Show the user where to look. The account email determines which vaults and subscription are available.

### Step 3 — Check subscription status

The user can check their subscription by logging into [obsidian.md](https://obsidian.md) with the account from Step 2. The Sync subscription must be active on that account.

### Step 4 — Compare account emails

The three likely causes, in order:

1. **Stale session token** (most common) — Fix: **Settings → About → Log out**, then log back in. This resolves the overwhelming majority of these retry loops.
2. **Wrong account** — The Settings → About email differs from the account that owns the subscription. Fix: log out and log in with the subscription-owning email.
3. **Lapsed subscription** — The subscription expired or wasn't renewed. Fix: renew at obsidian.md.

### Step 5 — Toggle Sync core plugin

If the account and subscription are correct but Access denied persists after a fresh login, the cached vault encryption key may be stale:

**Settings → Core plugins → toggle Sync off → restart Obsidian → toggle Sync on**

This clears the cached vault-key state without losing the vault.

### Step 6 — If still failing

The error may be server-side (Obsidian Sync outage) or a device that needs to be removed from the allowed devices list at obsidian.md. Check [status.obsidian.md](https://status.obsidian.md) for outages.

## Procedure: Broken Note Rendering Diagnostics

When a vault note looks correct in a text editor but renders wrong in Obsidian (headings stop showing after a certain point, content is invisible, sections don't appear in the outline), the cause is almost always unescaped HTML or XML tags in the markdown prose.

### Root cause

Obsidian's markdown renderer passes raw HTML through to the browser DOM. Two failure modes:

1. **Unclosed tag** — A single `<tagname>` without a matching `</tagname>` nests all subsequent content inside that element. This is why headings, code fences, and links suddenly stop rendering: the document structure is still there, but it's buried inside an unknown HTML element. Example: `applications/<app>` in prose — `<app>` opens an inline element that never closes.
2. **Balanced but non-standard tags** — Pairs like `<status>disabled</status>` render as unknown custom elements; the text content between them becomes invisible (the tag swallows it as element content, not prose).
3. **Unfenced XML blocks** — Multi-line XML/OSCONF snippets that are not wrapped in a ``` code fence — markdown renders them as HTML block elements, and since the custom tag names aren't standard HTML, subsequent rendering can be unpredictable.

### Diagnosis — find raw HTML tags outside code fences

```bash
f="/path/to/note.md"
awk '/^```/{inb=!inb} !inb && /<[A-Za-z][^>]*>/{print NR": "$0}' "$f"
```

This prints every line that contains a raw `<tagname>` or `</tagname>` that is NOT inside a fenced code block. Review the output for:
- Unclosed inline tags in prose (`<app>`, `<list>`, `<rule_dir>`) — wrap these in backticks: `` `<app>` ``
- Multi-line XML blocks — fence them with ```xml ... ```
- Balanced non-standard tags — backtick-wrap them too, because Obsidian treats them as HTML elements and hides the text content

### Fix

1. **Inline tag references** — wrap in backticks: `` `<tagname>` ``. This prevents Obsidian from treating them as HTML elements.
2. **XML config blocks** — wrap in a fenced code block:
   ```
   ```xml
   <tagname>value</tagname>
   ```
3. **Re-scan** — run the same awk command to confirm zero raw tags remain outside fences.

### Pitfall

- **A tag inside backticks is safe** — `grep -n '<[A-Za-z]'` will still find it (the literal `<` is there), but Obsidian treats it as a code span, not an HTML element. The awk scan above excludes backtick-wrapped tags because the `<` isn't followed by a bare `[A-Za-z]` at character level — actually it will still match. To verify that all remaining `<tag>` matches are inside backticks, check each match visually: backticked tags are surrounded by `` ` `` characters.
- **Balanced HTML pairs still break** — even if `<status>disabled</status>` opens AND closes, Obsidian treats the content `disabled` as invisible element content, not displayed text. Always backtick-wrap both tags together with their content.
- **The file itself is clean** — the headings ARE present on disk. If the awk scan returns nothing and the file has proper `#` headings, the rendering issue is not this problem. Move on to other diagnostics (Obsidian cache, plugin conflicts, or broken frontmatter).

## Pitfalls

- **Don't confuse vault encryption password with account password.** Obsidian Sync uses your Obsidian account password for authentication. The vault encryption password (set per-vault) is separate — wrong vault password gives "Decryption failed," not "Access denied."
- **The webtop's vault `.obsidian/` may be empty or incomplete.** The webtop vault directory exists but may lack a `.obsidian/` subdirectory. Do not assume a missing `.obsidian/` means the vault is corrupt — it means Obsidian hasn't been opened there yet or hasn't initialized config.
- **Check subscription status from the right account.** If the user has multiple Obsidian accounts (personal + work), they may be logged into the wrong one on the failing device. Compare the Settings → About email with the subscription owner email.
- **Don't stop/restart the webtop container for Sync issues.** The webtop container is always-on. Sync auth is typically a session-level problem in the app, not a container-level issue. Restarting the container is unnecessary and disrupts other running apps.

## Related Skills

- `vault-note-capture` — Writing highlighted notes to the vault (different concern from app operations)
- `docker-obsidian-web-desktop` — Deploying Obsidian in Docker (pre-installation concern)
- `local-knowledge-base` — Searching the vault for content
