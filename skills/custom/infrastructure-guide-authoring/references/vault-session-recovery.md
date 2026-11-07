# Vault File Recovery via Session Search

Use when the Obsidian vault at `~/My Vault/` is not accessible from the current environment (WebUI container, remote shell, CI runner) and you need to reference or update an existing vault file.

## Technique

Entra/Intune permission design doc (309 lines) and its existing implementation guide (486 lines) were both recovered from session history when the vault path wasn't mounted. The approach:

```
1. session_search(query="distinctive filename or topic", limit=3)
   → Returns sessions with FTS5 matches, including the anchor message

2. If match found, look for read_file calls in the session:
   session_search(session_id="...", around_message_id=..., window=5)
   → Shows what the agent read, including the full file content

3. Read the complete file from the tool result
   → The tool result contains the full content, not a summary

4. If the result is truncated, scroll further:
   session_search(session_id="...", around_message_id=prev_id, window=5)
```

## Key details

- **Search specificity** — Use the exact filename or a very distinctive substring. "Help Desk Entra Intune Permissions" found the session immediately.
- **Session link** — Each result includes a `@session:profile/id` link for direct reference.
- **Multiple files** — `search_files(target='files')` from the session found both `.md` files at the original vault path.
- **Content is in tool results** — The file content is in the `read_file` tool result, not in the assistant text. Scroll to the message_id of the `read_file` call.
- **Bookend_start/bookend_end** — These show the goal and resolution of the session, helping you confirm this is the right session before reading the full content.

## Limitations

- Only works if the file was read in a prior session on the same Hermes install
- Sessions may be pruned by retention policy
- FTS5 search is fuzzy but not semantic — exact keywords work best
- Large files may be truncated; continue reading with offset

## Example

```
# Find the session
session_search(query="NOMMA Help Desk Entra Intune Permissions", limit=2)

# The result shows match_message_id — scroll to the read_file call
session_search(session_id="407bd96f69e7", around_message_id=13899, window=5)

# The tool result at that position contains the full file content
# Copy it back into context to work with
```