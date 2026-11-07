# Obsidian Folder + Folder Note Setup

Create when a skill or workflow needs a destination directory for output files (drafts, reports, notes, logs) in the user's Obsidian vault at `/home/liam/My Vault/`.

## Folder Name Convention

- If the destination is a website: use the domain name (e.g. `liamdecareaux.com`) — matches existing pattern (`Rebootcyber.xyz`)
- If the destination is a project/topic: use a clear descriptive name

## Placement

Under the appropriate PARA area:

| Context | Location |
|---------|----------|
| Blog/portfolio area | `Areas/<domain-name>/` |
| Health/Homelab | `Areas/<existing-area>/<subfolder>/` |
| Project | `Projects/<project-name>/` |

## Folder Note Template

Create `<folder-name>.md` inside the folder with this structure:

```markdown
---
title: <Folder Name>
created: <YYYY-MM-DDTHH:MM:SS>
type: area
status: active
tags:
  - area
  - active
  - <tag1>
  - <tag2>
---

# <Folder Name>

<1-2 sentence description of what this folder is for>

## Purpose

<Why this folder exists and what goes in it>

## Standards

<Optional: conventions for files in this folder>

## Folder contents

```base
filters:
  and:
    - 'file.folder == this.file.folder'
    - 'file.path != this.file.path'
formulas:
  item: file.asLink()
properties:
  formula.item:
    displayName: File
  file.ext:
    displayName: Type
  file.mtime:
    displayName: Updated
views:
  - type: table
    name: Contents
    order:
      - formula.item
      - file.ext
      - file.mtime
```
```

## After Creation

- Verify the folder note renders in Obsidian (it should show a dynamic table)
- If the user has a `.base` file for auto-research projects, ensure the new folder is compatible
- Log the path in the task notes or reply so the user knows where it lives