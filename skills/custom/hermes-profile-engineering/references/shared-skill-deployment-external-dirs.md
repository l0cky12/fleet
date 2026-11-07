# Shared Skill Deployment via `external_dirs` — Worked Example

## Context

Deployed a shared `defuddle-web-extract` skill to 12 profiles using `skills.external_dirs`. This is the pattern for sharing one canonical skill across many profiles without copying it N times.

## Steps

### 1. Create shared skill

```bash
# Write SKILL.md to a neutral resource directory
mkdir -p /home/liam/Resource/hermes/skills/<skill-name>/
# Write SKILL.md with valid frontmatter (name, description)
```

### 2. Add `external_dirs` to each profile

```bash
for p in profile1 profile2 profile3; do
  hermes config set skills.external_dirs '["/home/liam/Resource/hermes/skills/<skill-name>/"]'
done
```

### 3. Handle the `--profile` flag inconsistency

`hermes config set --profile NAME` worked for most profiles but failed for one (`powershell-5.1-expert`) with `unrecognized arguments: --profile`. The failure is a shell/argument-parsing artifact, not a config issue.

**Fix:** Direct patch of the failing profile's config.yaml:

```yaml
# Before:
skills:
  external_dirs: []
# After:
skills:
  external_dirs:
    - /home/liam/Resource/hermes/skills/<skill-name>/
```

### 4. Verify

```bash
hermes -p <profile> skills list --source all --enabled-only | grep <skill-name>
# → skill-name  │ category │ local │ local │ enabled
```

## Profiles that received the skill

```
azure-infra-engineer, code-reviewer, deep-researcher, devops-engineer,
ios-developer, it-ops-orchestrator, orchestrator, powershell-5.1-expert,
powershell-7-expert, security-engineer, wiki-researcher, windows-infra-admin
```

## Installing npm packages without sudo

Node.js v20.19.2 was available but `npm` was not installed. `corepack enable npm` failed (EACCES on symlink). Workaround:

```bash
# Use the corepack npm shim directly with a user prefix
/usr/share/nodejs/corepack/shims/npm install -g <package> --prefix /home/liam/.local
```

Installed packages land at `/home/liam/.local/bin/` and `/home/liam/.local/lib/node_modules/`.