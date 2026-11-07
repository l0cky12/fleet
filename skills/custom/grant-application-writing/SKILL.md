---
name: grant-application-writing
description: Grant application narratives. Count-precise, humble tone.
---

# Grant Application Writing

Write concise personal statements, short-answer responses, and grant application narratives. Combines evidence-driven writing with the user's preferred style: humble but competent, concrete over abstract, and always within a strict word limit.

## Tone: the "humilzer" effect

The user's preferred register for personal narratives combines humility with competence. The voice is that of a capable practitioner who is still learning, not an expert who has arrived:

- **Start from a place of growth**, not innate skill. "I didn't start out loving networking. Studying for my CCNA changed that." vs. "I have always been passionate about networking."
- **Ground claims in concrete actions**, not personality traits. Not "I am a dedicated problem-solver" but "I built a home lab to practice VLANs and routing, and I'm the first person called when the school network breaks."
- **Acknowledge the learning curve.** Theory was hard until the application clicked. This is relatable and honest.
- **Focus on impact, not self-promotion.** The narrative centers on what the applicant can do for others (teach students, run the network) more than what the grant does for them.
- **Be specific.** One concrete moment (first successful VLAN config, tracing a packet that fixed a real outage) carries more weight than three abstract traits.

## Procedure

### 1. Understand the prompt

Identify the question type:
- **"Why this field?"** — needs an origin story + turning point. Structure: initial perception → study/experience → realization → current capability.
- **"What have you already done?"** — needs evidence, not enthusiasm. List specific projects, certs, hands-on work.
- **"Where do you want to go?"** — needs a trajectory: increased capability → autonomous operation → mentorship/impact on others.

### 2. Draft the narrative arc

Each answer follows a compressed three-beat structure:

1. **Hook** — one sentence establishing the starting point (often a misperception or challenge)
2. **Turning point** — what changed (a specific study experience, a hands-on moment, a realization)
3. **Where it leads** — what the applicant does now or will do with the opportunity

For "why" questions, the turning point is the most critical — it demonstrates self-awareness and genuine motivation.

### 3. Word-count precision loop

Word limits are hard constraints. Verify every time before delivering:

```bash
printf '%s' "<exact response text>" | wc -w
```

When over the limit, trim in this order:
1. Merge two supporting sentences into one
2. Drop a redundant example (keep the best one)
3. Cut modifiers and hedge words
4. Never delete the opening hook or closing punch — that is where the voice lives

When multiple rounds of trimming are needed, output the trimmed version and re-verify with `wc -w` immediately. Do not stop after the first draft if it is over the limit.

### 4. Apply unslap rules

Run the unslap checklist mentally before delivering every draft:
- No em dashes (rule 13), no parentheses
- No colon as mid-sentence connector (rule 14)
- No puffery, AI vocabulary, vague attributions
- Active voice
- Plain words over fancy ones
- No chatbot phrases, no sycophantic tone

### 5. Final delivery

Output the verified text in a copy-ready format. Always state the word count verification method and the headroom: "Verified N words by `wc -w`".

## Pitfalls

- **Word count drift during revision.** Every edit changes the count. Re-verify after every change, never assume a small edit kept it under.
- **Cutting the wrong part.** When trimming, the middle paragraphs compress; the opening and closing lines carry the voice and the impact. "Under word limits, cut the middle, not the ends."
- **Abstract traits over concrete evidence.** "I am passionate about networking" costs the same words as "I built a home lab to practice VLANs" but proves nothing. Favor the concrete.
- **Self-promotion without humility.** Grant readers respond to growth narratives ("I didn't get it at first, then it clicked") more than claims of innate talent. The humilzer voice is not self-deprecating; it is honest about the learning process.
- **Inventing credentials.** Do not fabricate experience, metrics, or scenarios. If the user has not mentioned a specific achievement, use a placeholder `[X]` or ask — never invent.
- **Forgetting the audience.** Every answer implicitly addresses "why should we fund you?" The narrative must answer that, not just tell a story.

## Narrative templates

### "Why networking?" (origin story)

Hook: I didn't start out loving [field].
Turning point: Studying for [cert/exam] changed that. [Abstract theory] was a slog until [specific hands-on moment]. It stopped feeling like memorizing and started feeling like [puzzles/problem-solving].
Current application: I built [specific lab/equipment] to practice [specific skill], and I'm [specific role/task] when [relevant scenario].
Pull: [Specific outcome — diagnosing a real outage, seeing a fix work, teaching a student] is what pulled me in.

### "Where do you want to go?" (trajectory)

Near-term capability: In [time frame] I want to [run/lead/manage] [target system], not just [maintain/keep it up].
Skill development: That means [specific cert/skill] and the confidence to [specific autonomous action].
Impact on others: I want to bring [students/colleagues] into it. If I teach [people] the way I learned — through [specific method] — they [graduate/are prepared] with [concrete outcome].
Closing value: [That outcome / that result] matters more to me than [the personal credential].
