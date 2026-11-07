# Reddit archive APIs (when Reddit blocks anonymous fetches)

Reddit's own endpoints (`www.reddit.com`, `old.reddit.com`, `api.reddit.com`,
including the `.json` suffix) bot-wall anonymous script fetches ("whoa there,
 pardner!" network-policy page). Redlib/libreddit public mirrors are flaky
(Anubis/CF challenges, empty bodies) — do not loop through a mirror list
hunting a live one.

Pivot by content ID to archive APIs that mirror Reddit's JSON shape:

## Arctic Shift (photon-reddit)

```bash
# Post by base36 ID (from URL: /comments/1wsigii/... → 1wsigii)
curl -sL "https://arctic-shift.photon-reddit.com/api/posts/ids?ids=<id>"

# Comments under a post, with field projection
curl -sL "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=<id>&limit=100&fields=author,body,score,created_utc"
```

## PullPush

```bash
curl -sL "https://api.pullpush.io/reddit/search/submission/?ids=<id>"
curl -sL "https://api.pullpush.io/reddit/search/comment/?link_id=<id>"
```

Rules:

- Full post JSON returned: `selftext`, `author`, `num_comments`, `created_utc`,
  flair, permalink — enough to summarize a thread without touching Reddit.
- Comments can lag or be incomplete: compare `retrieved_on` vs `created_utc`
  and treat `num_comments` as an upper bound, not a promise.
- Generic web search may index near-duplicate threads but not the exact post;
  the archive API is the direct route and includes the comment tree.
