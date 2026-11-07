# SkillSpector Evaluation — Worked Example

Evaluated: 2026-07-24
Source: https://github.com/nvidia/skillspector (13.6K stars, Apache-2.0)

## What It Is

SkillSpector is NVIDIA's security scanner for AI agent skills — detects 68 vulnerability patterns across 17 categories: prompt injection, data exfiltration, privilege escalation, excessive agency, supply chain, output handling, system prompt leakage, memory poisoning, tool misuse, rogue agent, anti-refusal, trigger abuse, dangerous code (AST), taint tracking, YARA signatures, MCP least privilege, and MCP tool poisoning.

## Model Compatibility

**No lock-in — works with the user's existing setup.**

- Default mode: static analysis (`--no-llm`) — no model needed, no API cost
- Optional LLM mode: supports OpenAI, Anthropic, or DeepSeek via `SKILLSPECTOR_PROVIDER`
- User's model (DeepSeek via OpenRouter) is actually listed as a supported provider for LLM analysis
- Static mode is the recommended default — zero API calls, zero billing impact

## Billing

- Static analysis: **$0** — no API calls, no model needed
- LLM analysis: optional, configurable per-provider
- No subscription, no API key required for static mode

## Architecture Role

SkillSpector is a standalone CLI tool, not a Hermes plugin or profile. It installs via `uv tool install` and lives on PATH — no profile-specific Python setup needed. The cron job runs it as a `no_agent: true` script.

## Feature Overlap Map

| SkillSpector feature | Hermes equivalent | Coverage |
|---|---|---|
| Scan skills for prompt injection | None — new capability | ✅ New |
| Scan skills for data exfiltration | None — new capability | ✅ New |
| Baseline/false-positive suppression | None — new capability | ✅ New |
| Risk scoring (0-100) | None — new capability | ✅ New |
| Batch scan 800+ skills | None — new capability | ✅ New |
| Scan newly installed community skills | 817 cybersecurity skills just installed | ✅ **Primary use case** |

## Relevance to User's Work

**High** — the user just bulk-installed 817 community-contributed cybersecurity skills. SkillSpector research says ~26% of skills contain vulnerabilities and ~5% show malicious intent. Scanning those skills is a natural security hygiene step.

## Setup Pattern

```
Install:         uv tool install 'skillspector[mcp] @ git+https://github.com/nvidia/skillspector.git'
Profile:         security-engineer (hosts the executable)
Cron schedule:   daily at 2am (no_agent: true — script runs, no LLM cost)
Mode:            --no-llm (static analysis only)
Baseline:        Accept all current findings on first run; future scans show only new issues
Script:          ~/.hermes/scripts/run-skillspector.sh
Deliver:         origin (back to WebUI or Telegram)
```

## Verdict

**Worth setting up.** Three reasons:

1. **No model/billing conflict** — static analysis mode costs $0, no provider lock-in
2. **Addresses a real risk** — 817 community-contributed skills are an unaudited supply chain
3. **Low maintenance** — one-time install, recurring cron, occasional baseline update

## Implemented Setup

- Installed via `uv tool install` → v2.4.4
- Cron job `skillspector-daily-scan`: `0 2 * * *`, daily at 2am
- Script: `/home/liam/.hermes/scripts/run-skillspector.sh`
- Baselines: `/home/liam/.hermes/.skillspector-baselines/<profile>.yaml`
- Mode: `--no-llm` (static analysis), `--recursive` (scans multi-skill directories)
- Silent when clean, reports only when new findings appear