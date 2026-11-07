# Tiered Note Format — Reference

This file shows the inline `<mark>` highlight structure for vault notes. **Do NOT use Obsidian callouts** for tiered highlighting.

## Inline Mark Pattern

Wrap only the key **words and phrases**, not the whole section.

```markdown
AI can function as a <mark style="background:#ff6b6b;color:#000">free, 24/7 external executive function support system</mark>
for ADHD brains — <mark style="background:#ffd43b;color:#000">not a replacement for therapy, coaching, or critical thinking</mark>,
but a tool to <mark style="background:#ff6b6b;color:#000">reduce cognitive load and bridge the gap between intention and action</mark>.
```

## Tier Colors

| Tier | Color | Hex | Coverage |
|---|---|---|---|
| **Critical** | Red | `#ff6b6b` | Core thesis, key decisions, pricing, must-remember frameworks |
| **Important** | Yellow | `#ffd43b` | Supporting depth, caveats, how-to context |
| **Notable** | Blue | `#a5d8ff` | Quotes, backstory, optional extras |

## Tier Guidelines

| Aspect | Critical | Important | Notable |
|---|---|---|---|
| **Quantity** | 2-5 per note | 3-6 per note | 2-5 per note |
| **Reader action** | Must remember | Should understand | Can skip |
| **Highlight scope** | Phrase-level only | Phrase-level only | Phrase-level only |

## Correct vs Wrong

✅ **Correct** — only key phrases highlighted:
> The cache-hit input is <mark style="background:#ff6b6b;color:#000">50x cheaper</mark> at $0.0028/1M vs $0.14.

❌ **Wrong** — whole section highlighted (defeats scanning):
> <mark style="background:#ff6b6b;color:#000">The cache-hit input is 50x cheaper at $0.0028/1M vs $0.14.</mark>