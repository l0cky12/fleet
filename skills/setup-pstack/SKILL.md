---
name: setup-pstack
description: Use when explicitly asked to configure pstack model roles or session routing.
---

1. Identify the active runtime, project scope and installed pstack plugin. Check available models and existing overrides without exposing credentials.
2. Summarize intended changes. Preserve unrelated roles, helper choices and routing unless explicitly requested.
3. Use the installed plugin's fully qualified `pstack:setup-pstack` instructions for that runtime. Never call this Fleet wrapper recursively. If unavailable, report the missing plugin and leave settings unchanged.
4. Back up affected settings before writing. Read back the result and distinguish saved configuration from verified runtime behavior.
