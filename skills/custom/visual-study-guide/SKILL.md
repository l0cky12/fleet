---
name: visual-study-guide
description: >-
  Use when the user wants an interactive HTML study page.
---

# Interactive Visual Study Guide

## Trigger

User says "give me an HTML page to learn X", "make a visual guide for Y", "I want something
interactive to study Z", or similar requests for self-contained HTML study materials on
technical certification topics (especially CCNA 200-301). The user is a visual learner
and this is a recurring request format.

## Procedure

### 1. Plan the content structure

CCNA topics follow: why-it-exists → core concepts → visual walkthrough → config
commands → comparison table → verification → quiz. Fit to the topic — don't force
sections that don't apply.

Always include:
- Exam traps (the wrong-answer the CCNA expects you to catch)
- Real IOS commands with expected output
- Comparison with related technologies where applicable

### 2. Write the HTML

**Layout conventions:**
- Dark theme (GitHub-dark: `#0d1117` bg, `#161b22` panels, `#58a6ff` accent)
- Single self-contained file — all CSS in `<style>`, all JS in one `<script>` at end
- Max width 960px, centered with `.wrap`
- Sticky nav bar with anchor links to each section
- Responsive via viewport meta + percentage-width SVG containers

**Visual elements (every guide):**
- SVG network diagram with animated packet walk (click buttons advance animation)
  - Inside/outside zones with dashed borders and different bg colors
  - Rectangles for hosts, circles for routers, IP labels under each device
  - Animated packet dots via requestAnimationFrame
- Comparison tables with dark styling
- Code blocks with dark backgrounds for IOS commands
- Tip/warn callout panels (green left-border for tips, yellow for warnings)

**Interactive quiz:**
- 5 multiple-choice questions
- Each button click reveals correct/incorrect feedback with explanation
- Quiz section at bottom of page
- Use `String.fromCharCode(65+j)` for A/B/C/D labels

**CSS variables (standard palette):**
```css
:root{
  --bg:#0d1117; --panel:#161b22; --panel2:#1c2330; --line:#2d3748;
  --text:#e6edf3; --muted:#8b949e; --accent:#58a6ff; --good:#3fb950;
  --bad:#f85149; --warn:#d29922; --inside:#1f6feb; --outside:#a371f7;
}
```

### 3. Serve via Tailscale

Host tailscale IP (from `tailscale ip -4`): 100.100.64.121.

```
cd /home/liam/Projects/ccna-study
python3 -m http.server 8080 --bind 0.0.0.0
```

Launch with `terminal(background=true)`. Verify with curl before reporting URL.

Ponytail: no framework, no bundler, no livereload. The file IS the app. python3
http.server is the only server you need.

### 4. Cleanup on request

When user asks to remove:
1. Delete the file: `rm /home/liam/Projects/ccna-study/<page>.html`
2. Kill the http.server process via `process_manage(action='kill', session_id=...)`

Never orphan servers — wastes a port and a process slot.

## Pitfalls

- **Server orphaned on page deletion.** Delete file AND kill process. A running server
  with a deleted file returns 404s silently.
- **Ponytail may strip quiz/animations.** These are not negotiable — the user is a
  visual learner and explicitly wants interactivity. Minimum viable page for THIS user
  includes quizzes and animations.
- **CCNA example IPs must follow RFC 5737.** 192.168.x.x for inside, 203.0.113.x or
  198.51.100.x for outside. Mixing them loses exam credibility.
- **Config command order.** `ip nat inside source static <inside-local> <inside-global>`
  — private first, public second. Flipped = backwards mapping, silent failure.
- **Interface NAT designation.** Both `ip nat inside` and `ip nat outside` required.
  Missing one = NAT silently never fires. The #1 lab trap.

## Reference

### Tailscale serving details

```
Host tailscale IP: 100.100.64.121
Port: 8080 (or next available)
URL: http://100.100.64.121:8080/<filename>.html
```

### Delivery in chat

After serving, provide the Tailscale URL AND use `::preview{file="/absolute/path.html"}`
on its own line for inline rendering in the Hermes desktop chat.