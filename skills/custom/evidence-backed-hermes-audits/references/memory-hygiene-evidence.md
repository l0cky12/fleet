# Memory Hygiene Evidence Pattern

Use this as a concise evidence checklist during a read-only Hermes personalization audit.

## Evidence categories

| Observation | Interpret as | Appropriate recommendation |
|---|---|---|
| Compact peer/profile card has no facts | No curated personalization layer is currently available through that backend | Propose a minimal reviewed profile schema; do not infer that no historical context exists. |
| Raw recall contains dates, completed tasks, task IDs, transient tool state, or old troubleshooting | History is being used as a substitute for durable memory | Propose curation/removal of time-bound material after user approval. |
| Recall contains assistant assertions such as capability claims, promises, or claimed outcomes | Non-user data contaminates user-memory context | Exclude it from durable user memory. |
| Several entries repeat the same style or approval preference | Preference duplication creates prompt noise | Consolidate into one declarative preference record. |

## Minimal review questions

1. Is the item stable for more than a week and likely to prevent future user repetition?
2. Is it a user preference or environment fact rather than an assistant claim or task outcome?
3. Is it sensitive, personally identifying, credential-like, or more specific than assistance requires?
4. Is it independently confirmed by the user or recurring behavior?
5. Would a compact replacement retain the value while reducing injected context?

## Safe proposed schema

```yaml
response_preferences:
  style: [concise, structured, actionable]
  technical_artifacts: [complete copy-pasteable prompts and scripts]
  epistemic_clarity: separate confirmed facts from assumptions and recommendations
change_control:
  require_explicit_approval_before_persistent_or_consequential_changes: true
```

Do not apply this schema automatically. Present it as a proposed curation target and request explicit approval before memory writes or removals.
