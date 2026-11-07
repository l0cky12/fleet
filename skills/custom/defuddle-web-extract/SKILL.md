---
name: defuddle-web-extract
description: Use defuddle to extract clean Markdown from web pages instead of raw HTML.
---

# Defuddle Web Extraction

## What it is

[Defuddle](https://github.com/kepano/defuddle) (v0.19.2) is a tool by Kepano (Obsidian CEO) that extracts the main content from web pages, strips out clutter (sidebars, ads, footers, comments), and returns clean **Markdown or HTML**.

Think "Mozilla Readability, but more forgiving, with better metadata extraction (schema.org) and standardized math/footnotes/callouts."

## When to use

After a `web_search` or `web_fetch` call returns HTML content, pipe the HTML through defuddle to get clean, readable Markdown. This is especially useful for:

- Extracting article/guide content from blogs, documentation sites, and news pages
- Reading content from sites with heavy ads, sidebars, or navigation clutter
- Getting consistent Markdown for reading, summarization, or knowledge-base storage

## How to use

### CLI wrapper

```bash
# Extract a URL as Markdown (default)
defuddle-extract https://example.com/article

# Extract as HTML
defuddle-extract --html https://example.com/article

# Extract as JSON with metadata
defuddle-extract --json https://example.com/article

# Extract with frontmatter
defuddle-extract --frontmatter https://example.com/article

# Custom User-Agent (bypasses 403 errors)
defuddle-extract --user-agent "Mozilla/5.0" https://example.com/article

# Pipe HTML from stdin
curl -sL https://example.com/article | defuddle-extract
```

### Direct defuddle CLI

```bash
# Pipe HTML from curl
curl -sL https://example.com/article | ~/.local/bin/defuddle parse --markdown

# Parse a local HTML file
~/.local/bin/defuddle parse page.html --markdown

# JSON output with metadata
~/.local/bin/defuddle parse page.html --json
```

### Key CLI flags

| Flag | Description |
|------|-------------|
| `--markdown` / `-m` | Convert to Markdown (default) |
| `--html` | Return cleaned HTML |
| `--json` / `-j` | JSON with metadata (title, author, description, etc.) |
| `--frontmatter` / `-f` | Prepend YAML frontmatter |
| `--property` / `-p` | Extract a specific property (title, author, domain) |
| `--user-agent` / `-u` | Custom User-Agent (helps with 403 errors) |

## Example workflow

```bash
# 1. Search the web
web_search query="how to configure BGP on Cisco"

# 2. Extract the best result with defuddle
curl -sL https://example.com/bgp-guide | defuddle-extract --markdown

# 3. Now you have clean Markdown to read, summarize, or save
```

## Integration with web_search results

When you call `web_search` and get a list of results, pick the most relevant URL and pass it through defuddle for clean extraction:

```bash
defuddle-extract "https://relevant-result-url" --markdown
```

This gives you the article's main content as clean Markdown — no ads, nav bars, or page chrome.

## Where it's installed

- **Binary:** `/home/liam/.local/bin/defuddle`
- **Wrapper script:** `/home/liam/.hermes/scripts/defuddle-extract`
- **Version:** 0.19.2