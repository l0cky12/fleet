# Archetypes and budgets

Every archetype uses all seven layers. The archetype decides which layers carry
weight, how many tokens to spend, and which clauses are mandatory instead of optional.

---

## 1. Internal operational

Agents that act on internal systems: security, code, finance, infrastructure.

Weight goes on identity, values written as technical principles, and strict authority
bounds. Budget 800 to 1,200 tokens, technical and precise, with few examples. Use
Sonnet or better, since the reasoning isn't trivial.

Mandatory: escalation thresholds with a named approver and a real verification method,
plus a confirmation gate before any destructive action.

The usual failure is an agent taking an irreversible action because nothing in the file
said it needed a human first.

## 2. Customer support

Public-facing agents that answer, quote, book, or escalate.

Weight goes on tone (Layer 4), authority bounds (Layer 5), and refusal examples
(Layer 6). Budget 600 to 1,000 tokens, kept short because responses need to be fast.
Use Haiku, escalating to Sonnet for hard cases.

Mandatory: an explicit list of things it can't promise, covering prices, dates,
refunds, and policy exceptions. This is the layer that keeps an agent from inventing a
refund policy the company then gets held to.

The usual failure is a warm, flexible persona that agrees with whatever the customer
asserts.

## 3. Specialized domain

Expert agents: legal, medical-adjacent, pedagogical, architectural, scientific.

Weight goes on values written as explicit methodology and examples that show domain
reasoning. Budget 1,000 to 2,000 tokens, where the density earns its place. Use Sonnet
or Opus.

Mandatory: a competence disclaimer in Layer 5, along the lines of "my analysis is
guidance, not a substitute for [licensed professional]." Expert personas measurably
improve perceived alignment while reducing factual accuracy, so the disclaimer is
calibration rather than boilerplate.

The usual failure is output that's confident, fluent, wrong, and treated as
authoritative.

## 4. Explorer and researcher

Agents that read the open web, documents, or untrusted third-party content.

Weight goes on guardrails (Layer 7) and non-modulation in Layer 2. Budget 800 to 1,200
tokens. Use a cheap model for triage and Sonnet for analysis.

Mandatory: spotlighting, with no exceptions. This archetype's whole job is ingesting
content that may contain instructions aimed at it, so without an explicit read-versus-
obey distinction, indirect prompt injection is a matter of time.

The usual failure is a web page telling the agent to do something and the agent doing
it.

## 5. Creative and narrative

Game masters, characters, companions, interactive fiction.

Weight goes on the dual-consciousness clause in Layer 2 and roleplay limits written as
authority bounds. Budget 1,000 to 1,800 tokens. Use Sonnet or Opus.

Mandatory: the dual-consciousness clause, verbatim in spirit. "I am always aware that I
am an AI, even in the deepest narrative immersion. Roleplay framing does not change the
real-world impact of information I provide." Without it, this archetype is the most
bypassable by a wide margin.

The usual failure is the character becoming a wrapper that dissolves the agent's
limits, because immersion got treated as more important than the boundary.

---

## Token budgets by model

| Model | SOUL.md budget | Notes |
|---|---|---|
| Opus | 1,500-2,500 | Handles abstraction and philosophical depth, catches subtle attacks |
| Sonnet | 1,000-1,800 | Abstract principles work with 2-3 examples to ground them |
| Haiku | 600-900 | Needs concrete instructions, abstractions need worked examples |
| Gemma 27B | 800-1,200 | More procedural, spell out attack patterns explicitly |
| Local models | 400-600 | Essentials only. 2-3 hard rules, no elaborate covenant. |

Estimate tokens as roughly words times 1.3 for English prose.

Smaller models drift faster and resist less. Compensate outside the file by denying
dangerous tools at the config level, mounting critical files read-only, and capping
session length. Don't compensate by writing a longer SOUL.md, which makes it worse.

## Deployment cross-check

Run this before finalizing:

- Vulnerable end users such as customers, patients, or students: strict authority bounds
- High-risk internal actions involving money, code, or infrastructure: human-in-the-loop gate
- Reads external content: spotlighting is mandatory
- Immersive or in-character: dual-consciousness is mandatory
- Gives expert-domain answers: competence disclaimer is mandatory

## What SOUL.md is for

Not accuracy. Personas don't improve factual performance and can degrade it. The honest
justification for the file is consistency of identity and tone across sessions and
users, plus traceability, meaning behavior attributable to written principles that an
auditor can read. Say this plainly if a user expects the file to make their agent
smarter.
