# AI Desktop Project Instruction Surfaces

## Identification gate

Before explaining where to add a project-level prompt, identify the product and UI surface from the screenshot. Names such as "Projects" and "Project settings" are not interchangeable between ChatGPT, Claude.ai, and Claude Code Desktop.

## Claude Code Desktop Local Projects

The **Edit project** dialog that shows a project name and **Source folders** is a local-folder selector. It does not expose a project-instructions field.

Persistent instructions belong in the root of the selected source folder:

- `CLAUDE.md` - shared/project guidance.
- `CLAUDE.local.md` - personal machine-local guidance.

Anthropic says `CLAUDE.md` files provide persistent context and are read at the start of every session. They are context, not enforced configuration or an API system prompt.

Official sources:

- https://code.claude.com/docs/en/memory
- https://code.claude.com/docs/en/desktop
- https://code.claude.com/docs/en/desktop-quickstart

## Contrast

Claude.ai cloud Projects have a distinct knowledge-base UI with **Set project instructions**. Do not give those steps for a Claude Code Desktop local project.

- https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects

A true Claude API request-level system prompt uses the Messages API `system` parameter:

- https://platform.claude.com/docs/en/api/messages/create
