---
name: 'hugo-blog-publishing'
description: 'Use when publishing content to a Hugo static site blog.'
version: '1.0'
tags: ['hugo', 'blogging', 'deployment', 'static-site']
related_skills: ['infrastructure-guide-authoring', 'document-production']
---

## When to Use

- Adding a new blog post and publishing it to liamdecareaux.com
- Updating an existing post (typo fix, content revision, re-publishing)
- Re-deploying the site after repo-level changes (theme, config)
- Diagnosing a failed deployment (SSH, Hugo build, missing post)

Do NOT use for: writing infrastructure guides (use infrastructure-guide-authoring instead), vault notes, or non-Hugo static sites.

# Hugo Blog Publishing

Use when creating and publishing content to a Hugo static site blog.

## Always-on rules

- The post file goes in `content/blog/<slug>.md` within the Hugo repo root.
- Front matter must be TOML (+++ delimiters) with these fields:
  - title: Title Case string
  - date: ISO 8601 with timezone offset (e.g. `2026-10-13T17:55:00-05:00`)
  - summary: one-sentence string
  - tags: array of short strings
- Top heading after front matter: `## Title Case`.
- Section headings at same level must use the same case (all Title Case or all Sentence case, whichever the existing posts use).
- Build from repo root with `hugo --minify`.
- Commit and push before attempting deploy.

## Procedure

### 1. Understand the site style

Before writing, extract an existing post URL via web_extract to match tone, structure, and front matter format:

```
web_extract(urls=["existing post URL or the blog homepage"])
```

Note heading style, section structure, paragraph density, where code blocks appear, and how the conclusion is handled.

### 2. Write the post

Create the file at `content/blog/<slug>.md`. Match front matter format and heading conventions from step 1.

### 3. Build and verify

From the Hugo repo root:

```
hugo --minify
```

Confirm the post generates by checking the page exists in the output, never by exit code alone — a clean build (exit 0) can silently omit a post:

```
ls public/blog | grep <slug>
```

If it is missing, run `date` on the build host and compare against the front matter date before touching anything else (see future-date pitfall).

### 4. Version control

```
git add content/blog/<slug>.md
git commit -m "Add <title> blog post"
git push origin main
```

### 5. Deploy

Run the deploy script from the repo root:

```
./deploy.sh
```

If `deploy.sh` fails with an SSH timeout, do not retry blindly. Check whether the live site is still responsive via curl, then ask the user how to reach the VPS — it may be on a nonstandard port, behind a jump host, or on Tailscale. The SSH credentials and host are embedded in the deploy script itself.

### 6. Verify published

Visit the blog site and confirm the new post renders with formatting intact.

## Pitfalls

- **Front matter delimiter**: This blog uses TOML (+++), not YAML (---). Using --- front matter fails with a confusing Hugo error. Always read an existing post's first 5 lines before writing a new one.
- **Date format order**: Posts are ordered by front matter date. Omitting the timezone or using date-only `2026-10-13` can put the new post in the wrong position. Use ISO 8601 with offset.
- **Future-dated posts vanish silently**: Hugo does not render content whose `date` is in the future at build time — and it does NOT error. Symptom: `hugo --minify` exits 0 with no warnings, but the page is absent from `public/`. The build host clock may run UTC while the author thinks in America/Chicago (UTC-05:00): a front matter date of `18:30-05:00` is `23:30 UTC`, still future on a UTC host. Run `date` on the build host first, choose a timestamp safely in the past (earlier in the current local day or the prior day), rebuild, and verify the page appears in `public/`.
- **Push to l0cky12 repos needs the right identity**: git-over-HTTPS uses the active gh credential (`gh auth status`), which may be a different GitHub account (`ldecareaux`) that has no access to `l0cky12/*` repos — push fails 403 `Permission ... denied`. SSH authenticates as `l0cky12`. Fix before pushing: `git remote set-url origin git@github.com:l0cky12/<repo>.git` or `gh auth switch -u l0cky12 && git push origin main` (switch back after).
- **Build from root**: `hugo --minify` must run from the repo root where `config.toml` lives. Running from a subdirectory produces a wrong build (empty public/ or missing theme).
- **SSH failure on deploy**: The deploy script is `rsync` to a remote host. If SSH times out, do not change the script — the credentials and host are hardcoded for a known environment. The failure is a connectivity problem (firewall, VPN, port) on this runner, not a script bug. Report it and ask the user for the access path rather than guessing ports or passwords.