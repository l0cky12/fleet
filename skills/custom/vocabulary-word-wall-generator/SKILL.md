---
name: vocabulary-word-wall-generator
description: "Generates a grade-appropriate vocabulary list or classroom word wall for a given unit, topic, or standard, with kid-friendly definitions, example sentences, and optional visuals/categorization. Use this whenever a teacher asks for vocabulary words, a word wall, key terms, or a glossary for a unit or lesson — even if they just name a topic and grade level (e.g. 'vocab list for a 3rd grade weather unit' or 'word wall for photosynthesis'). Works across subjects — math, ELA, science, social studies."
---

# Vocabulary / Word Wall Generator

A skill for producing a ready-to-use vocabulary list or printable word wall for a classroom unit.

## When to use this

Trigger on requests like:
- "Give me vocabulary words for [topic]"
- "Make a word wall for [unit]"
- "What are the key terms for [standard/topic]?"
- "Glossary for my [subject] unit on [topic]"

## Inputs to gather

Ask only for what's missing and can't be reasonably inferred:

1. **Grade level** (determines vocabulary complexity and definition reading level)
2. **Subject and topic/unit** (e.g., "5th grade science, water cycle")
3. **Number of words** — default to 8–12 if not specified
4. **Format preference** — plain list, printable word wall cards, or a table (default: a table with columns for word wall use)
5. **Standard alignment**, if the teacher names one (align vocabulary to what that standard actually requires)

Don't block on asking — if grade and topic are given, proceed with sensible defaults for the rest.

## Output format

Default output is a table with these columns:

| Word | Kid-Friendly Definition | Example Sentence | Category (optional) |

- **Word**: the term itself, capitalized as it would appear on a word wall
- **Kid-Friendly Definition**: written at or slightly below the stated grade's reading level — short, concrete, no circular definitions (never define a word using the word itself or an equally hard synonym)
- **Example Sentence**: uses the word in a context relevant to the unit, not a generic sentence
- **Category**: only include this column if the topic benefits from grouping (e.g., "causes" vs. "effects," or "nouns" vs. "verbs" for ELA) — omit the column entirely if it doesn't add value

If the teacher asks for printable word wall cards instead of a table, format each word as its own block:

```
WORD
Definition: [kid-friendly definition]
Picture idea: [one simple, concrete visual suggestion a teacher could draw or find, e.g. "a thermometer" for 'temperature']
```

## Word selection rules

- Choose words that are actually *unit-critical* — the terms students need to understand and use to demonstrate mastery of the topic, not just any word that appears in a text about it.
- Order roughly from foundational to more advanced within the unit.
- Match Tier 2 (general academic, e.g., "analyze," "predict") and Tier 3 (domain-specific, e.g., "photosynthesis," "numerator") words as appropriate — call out which is which only if the teacher seems to want that distinction (e.g., for ELA-specific vocabulary instruction).
- Avoid words far above the stated grade band's typical vocabulary unless the topic specifically requires it (in which case, simplify the definition further to compensate).

## Example

**Request:** "Word wall for a 4th grade unit on the water cycle, 6 words"

**Output:**

| Word | Kid-Friendly Definition | Example Sentence |
|---|---|---|
| Evaporation | When water heats up and turns into an invisible gas that rises into the air | The puddle disappeared because of evaporation on the hot sidewalk. |
| Condensation | When water vapor cools down and turns back into tiny water droplets | Condensation formed on the cold glass of lemonade. |
| Precipitation | Water that falls from clouds, like rain, snow, or hail | We saw precipitation fall as heavy rain during the storm. |
| Collection | When fallen water gathers in oceans, lakes, and rivers | The river is part of the water cycle's collection stage. |
| Water Vapor | Water in the form of an invisible gas in the air | Water vapor rises into the sky before it becomes a cloud. |
| Water Cycle | The repeating path water takes as it moves through evaporation, condensation, precipitation, and collection | Our class drew a diagram to show the whole water cycle. |

## Notes for Claude

- If the teacher wants the list tied to a specific standard, briefly check that the chosen words actually reflect what that standard assesses, not just topic-adjacent vocabulary.
- If asked, offer to also produce a matching quick vocabulary quiz or matching activity — but only as a follow-up, not by default.
