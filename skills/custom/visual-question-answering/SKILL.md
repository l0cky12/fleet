---
name: visual-question-answering
description: "Use when answering questions shown in screenshots or images."
version: 1.0.0
---

# Visual Question Answering

## Use when

A user uploads a screenshot or image and asks what it says, which option is correct, or asks a factual question grounded in the visible content.

## Workflow

1. Read the image before answering. If a `vision_analyze` tool is available, use it and ask it to transcribe the question and all visible choices. If no vision tool is available locally (tool_search finds no match), try OCR via local terminal first: copy the image to scratch, then `tesseract <scratch-path> stdout 2>/dev/null`. Tesseract handles text-heavy screenshots (terminals, dialogs, logs, code) in <1s. If the OCR output is sufficient to answer the question (clear text, straightforward labels), use it. Only if the image contains complex UI state (checkbox checked/unchecked, colored chips, icon semantics, layout-dependent regions) or OCR produces gibberish, spawn a vision-capable subagent via `delegate_task`. **Before dispatching, copy the image file to scratch** (`cp <attachment-path> $TMPDIR/`) so the path is stable across the subagent's lifecycle. Pass the absolute scratch path in **both** the `images=["<scratch-path>"]` parameter **and** the `context` string — the images parameter does not reliably deliver image data to all subagent models, so the context path serves as a fallback. Have it transcribe the image; answer from its transcription.

**Vision subagent performance pitfall:** the subagent can take 10-20 minutes and may hit `max_iterations`, returning TRUNCATED with only partial transcription. Mitigations:
   - Keep the transcription prompt extremely tight — one sentence: "Transcribe everything visible in this image: every header, cell, label, timestamp, and status." Never ask it to also analyze, explain, or route — that adds turns and burns iteration budget before the transcription itself is delivered.
   - A TRUNCATED return does NOT mean the transcription was lost. Read the full stored summary file from the delegation's output (`~/.hermes/profiles/orchestrator/cache/delegation/live/<deleg-id>/task-0.log` or `subagent-summary-*.txt`). The truncation is in the delivery notification's context budget, not in the on-disk output. The transcription is typically complete on disk even when the notification shows `[TRUNCATED]`.
   - If the transcription still seems incomplete (a key value is missing that would change the answer), re-dispatch with a narrower scope: transcribe only the missing region.

2. If the question is factual, legal, medical, financial, current, or otherwise consequential, verify the answer against an authoritative source. Prefer an official primary source (for example, the relevant government agency or statute).
3. For administrative screenshots, first identify the page's action semantics: determine whether a checkbox means enable, disable/exclude, assign, or remove. If the semantics are not visible, do not give a definitive check/uncheck instruction; ask for the surrounding heading or a wider screenshot.
4. When the screenshot concerns licensing, access, security, or policy, state the minimum required service/permission separately from optional services, and recommend a pilot before broad changes. Preserve required dependencies explicitly.
5. Treat course wording and course feedback as the controlling answer key for a training quiz. Statutes may provide nuance that differs from an over-simplified choice; do not override the course's marked result based on a general legal inference. When the user says an answer was wrong, acknowledge it, give the corrected letter only (plus answer text if useful), and retain that correction for subsequent questions in the same quiz.
6. If the image contains a straightforward quiz question and the correct choice is clear, answer in the shortest useful form: **letter. Answer text.**
7. For a request to describe the image, transcribe the visible question and choices without assuming the user wants the answer.
8. If part of the question or options are cropped, say exactly what is missing rather than infer it.

## Reporting style

- Default to one direct answer, not a long explanation.
- State only the relevant answer and a brief reason when helpful.
- Do not claim a legal rule is verified unless an authoritative source was checked.

## Safety

- For real-time child-safety concerns, prioritize immediately contacting the appropriate emergency or child-protection authority rather than treating the situation as a quiz.
- Distinguish general informational guidance from jurisdiction-specific legal advice.
