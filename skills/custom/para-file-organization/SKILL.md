---
name: para-file-organization
description: "Use PARA layout for /home/liam files; Archive compresses."
version: 1.1.0
author: Hermes Orchestrator
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [para, file-management, organization, archive, storage, home-layout]
    category: productivity
    always_load: false
---

# PARA File Organization

Use whenever creating, moving, renaming, or archiving files or directories for
this user under their home area. Liam asked to always follow the PARA method
for project/area/resource/archive file management. This is a standing
convention, not a one-off — check it before you drop files anywhere.

## Top-level layout (under /home/liam)

| Folder | Purpose | Typical contents |
|---|---|---|
| `Projects/` | Active, bounded work with an end | app repos (`nomma-it-app`), scratch/poc dirs (`claude-calc-test`), scripts, task specs |
| `Area/` | Ongoing areas of responsibility (no end date) | recurring responsibilities, admin domains |
| `Resources/` | Reference material to pull from | docs, reference docs, toolkits |
| `Archive/` | Anything no longer active | completed/inactive projects — **always compressed** |

## Placement rules

1. Every file or directory written to `/home/liam/Projects/` MUST go inside a
   topical project subdirectory. Determine the folder by what the work is about:
   
   | Work topic | Project folder |
   |---|---|
   | Hermes agent profile builds, audits, config changes | `hermes-agent/` |
   | NOMMA IT app development, guides, PR work | `nomma-it-app/` |
   | Arch Linux auto-deployment | `arch-autodeploy/` |
   | Phishing game / training | `phishing-game/` |
   | Anything else | `<topic-based-name>/` |

   Never write a file directly into `/home/liam/Projects/` — always pick or
   create a project folder first. A file about a profile build belongs in
   `hermes-agent/`, not loose in `Projects/`.

2. Move (don't copy) files to the correct PARA area when the destination fits.
3. Before creating a dir, confirm the target PARA folder exists; create it only
   if genuinely missing.

## Archive compression rule (Liam's explicit preference)

Anything placed into `Archive/` is **compressed to save storage**. Do not just
`mv` a folder into Archive — package it (e.g. `tar`/`zip`, then remove the
loose copy) before it lands there, or flag that it needs compression if the
act hasn't happened.

## Pitfalls

- Loose file in `Projects/` root. Every file needs a project folder — derive
  the folder from what the work is about, never leave the file unassigned.
  'hermes-related work → hermes-agent/', 'nomma-it-app work → nomma-it-app/'.
  A flat file in Projects root is always wrong.
- Don't scatter bare dirs off `/home/liam/` — they belong under a PARA folder.
- Don't assume `Archive` should hold uncompressed copies; the whole point is
  storage savings, so an uncompressed Archive put is incomplete.
- Keep the naming/location consistent with existing projects (e.g.
  `/home/liam/Projects/nomma-it-app`, `/home/liam/Projects/arch-autodeploy`).