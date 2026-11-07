---
name: music-league-theme-matching
description: "Match songs in Spotify history to Music League themes."
author: Liam
license: MIT
version: 1.0.0
metadata:
  hermes:
    tags: [spotify, trackerr, musicbrainz, music-league]
---

# Music League Theme Matching

## When to Use

The user sends a Music League round prompt (a theme like "a song mentioning a US state" or "food or drink in the title") and asks you to find a song from their actual Spotify listening history. This replaces guesswork and web-wide searching with real listening data.

## Overview

Find songs from the user's actual listening history (via Trackerr MCP) that contain a theme word in the title, for submitting to a Music League round.

## Procedure

### 1. Query Trackerr for artist pool

Trackerr MCP lives at `https://hermes.tail36fb9.ts.net:8447/mcp` with `Authorization: Bearer <token>`. The token lives in `~/.hermes/config.yaml` under `mcp_servers.trackerr`.

Use Python MCP client to call `top_artists`. The tool schema:
- `limit`: number, 1–100 (default 25)
- `range`: enum `24h | 3d | 7d | 30d | 90d | 180d | 365d | all` (default `365d`)

**Pitfall:** the default `limit=25` is too small. The user will say "give me more" if you only scan 25. Always call with `{"limit": 100, "range": "all"}` to get the full history on the first pass.

### 2. Prepare the theme word list

Compile every word that could match the theme. For food/drink rounds, include: every food, drink, ingredient, cooking term, condiment, utensil, meal name, and slang. Broad lists generate more candidates; narrow lists miss obvious songs.

Remove common false-positive words from the list before querying (or handle with word-boundary regex):
- Generic words that produce noise in band names, commentary tracks, or venue tags
- Words that are also people's names ("Pepper", "Sherry") — keep if the user would accept the food sense, but the hit count may be inflated

### 3. Query MusicBrainz per artist

Pattern for each artist:
```
https://musicbrainz.org/ws/2/recording/?query=artist:"NAME" AND recording:(WORD1 OR WORD2 OR ...) AND status:official&fmt=json&limit=50
```

**Rate limiting:** 3 seconds between queries minimum. Retry on HTTP 503 (Service Unavailable) with 8s backoff, up to 4 attempts. A 503 on the first artist means the server is warm — retry all that got a 503.

Use word-boundary regex `(?<![a-z])WORD(?![a-z])` to match each term — avoids "Tea" hitting "Team" or "Ale" hitting "Maleficent".

### 4. Filter out non-canonical recordings

Skip recordings whose title contains any of: `live`, ` session`, `cover`, `tribute`, `karaoke`, `remix`, `instrumental`, `commentary`, `demo`. These are usually venue tags, bootlegs, or bonus-track noise.

### 5. Verify against releases

Each recording's `releases[]` list contains `{release: {title, ...}, date: "YYYY"}`. Check that real releases exist — recordings without a release date or with only commentary/demo releases are probably false positives from compilation albums or archival dumps. Include the release title and date in the output so the user can verify.

### 6. Recommend by play weight

Prefer from artists with the highest play counts. The user plays these songs — a recognizable pick from a heavy-rotation artist beats an obscure hit from a low-play one. If asked for alternatives, mention both.

### 7. Present as a concise table

| Song | Artist | Theme word | Notes |

First: top recommendation. Below: alternatives with the same format. Say why the top pick wins.

## Common pitfalls

- **Default limit=25 is not enough.** The user will ask for more. Start with limit=100, range=all to avoid needing a second pass.
- **Not all MB matches are real songs.** Many commentary tracks, live venue tags, and demo bootlegs match but aren't valid entries. Always filter non-canonicals and verify release dates.
- **MusicBrainz uses word-level tokenization, not substring.** A query for "coke" will not find "Cocoa" but will find "Coke" as a token. That's MB's search engine behavior, not your regex.
- **The same recording appears multiple times per different releases.** Deduplicate the same title+artist combination when presenting — show at most one line per song, listing release info inline.
- **Rate-limited mid-batch.** If the first few artists hit 503, the server is busy. Wait 8s and retry the failed ones. All artists will go through on retry.
- **Pun titles count.** "Brain Stew" is a valid food-round answer even though it's a pun unless the round explicitly requires literal food/drink.
