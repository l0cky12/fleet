# Hermes profile-distribution research receipt

Use this reference when evaluating public GitHub material for a Hermes multi-profile plan without installing it.

## Classification rule

Count a repository as an **actual Hermes profile distribution** only after verifying a root `distribution.yaml`. Inspect `name`, `version`, `hermes_requires`, `env_requires`, and `distribution_owned`, then inspect referenced `SOUL.md`, `config.yaml`, and `skills/`.

A `SKILL.md` in the official Hermes repository is a **Hermes-native building block**, not an installable specialist profile. Official docs or `cli-config.yaml.example` are **format/config references**, not role profiles. Exclude generic prompts and unrelated agent frameworks.

## Verified examples — 2026-08-05

| Source | Classification | Direct evidence | Maintenance signal / caveat |
|---|---|---|---|
| https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/profile-distributions.md | Official format reference | Documents root `distribution.yaml`, `SOUL.md`, `config.yaml`, `skills/`, `cron/`, and manifest fields. | Official main was pushed 2026-08-05. The page is a reference, not a ready-made profile. |
| https://github.com/codegraphtheory/hermes-profile-template/blob/main/distribution.yaml | Community full distribution | `name: hermes-profile-template`; `hermes_requires: ">=0.12.0"`; explicit `distribution_owned`. | Pushed 2026-06-30; not archived; 40 stars at check time. It is a profile-authoring template, not an operational role agent. |
| https://github.com/Osraka/web3-oss-scout-hermes-profile/blob/main/distribution.yaml | Community full distribution | `name: web3-oss-scout`; `hermes_requires: ">=0.12.0"`; ships `skills/` and `cron/`. | Pushed 2026-06-19; not archived; no adoption signal at check time. Domain is Web3, so use as structure/safety evidence only. |
| https://github.com/NousResearch/hermes-agent/blob/main/skills/github/github-code-review/SKILL.md | Official skill building block | Description: `Review PRs: diffs, inline comments via gh or REST.` | Strong source for a reviewer profile’s capability, not a reviewer distribution. |
| https://github.com/NousResearch/hermes-agent/blob/main/skills/software-development/systematic-debugging/SKILL.md | Official skill building block | Description: `4-phase root cause debugging: understand bugs before fixing.` | Supports debugging methodology only. |
| https://github.com/NousResearch/hermes-agent/blob/main/skills/research/llm-wiki/SKILL.md | Official skill building block | Description: `Karpathy's LLM Wiki: build/query interlinked markdown KB.` | Supports a wiki-researcher role, not a packaged profile. |

## Reusable research method

1. Prefer official `NousResearch/hermes-agent` repository paths and official documentation.
2. Read GitHub raw/contents API data for manifests and config rather than relying on snippets.
3. If GitHub unauthenticated code search is unavailable, use the public repository tree/contents APIs to enumerate `distribution.yaml`, `SOUL.md`, `config.yaml`, and `SKILL.md` paths.
4. Record compatibility separately from maintenance: branch, pushed date, archived status, stars/releases, and `hermes_requires` are evidence, but do not prove the target’s installed Hermes version will run it.
5. Keep frontend and backend separate. Report missing Entra/PowerShell, Wazuh/Zabbix/threat-detection, Proxmox/DevOps, or true frontend-engineer distributions as gaps rather than relabeling generic sources.
6. For a research-only request, provide direct URLs, exact evidence, provenance, maintenance signal, mapping, caveats, and no installation recommendation.
