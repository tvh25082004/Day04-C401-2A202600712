---
name: youtube_search
track: bonus
kind: live_api
provider: YouTube Data API v3 (no key needed: uses Invidious public instances)
requires_env: []
inputs: [query, max_results, sort_by]
outputs: [tool, query, items]
side_effect: false
---
# youtube_search

Searches YouTube via a public Invidious mirror. Returns title, channel,
view count, length, and the watch URL.

Use when the user wants a **video / talk / tutorial** rather than an
article or a tweet. Pair with `format` if the user wants a digest.

This tool is read-only; it does NOT play or download videos.

## Returns

```json
{
  "tool": "youtube_search",
  "query": "...",
  "items": [
    {"title": "...", "channel": "...", "views": 12345, "length": "10:23",
     "published": "2024-05-12", "url": "https://youtube.com/watch?v=..."}
  ]
}
```

## Notes

- Uses the Invidious public API. No API key required.
- The first Invidious instance that responds is used; on failure the tool
  falls back to the next mirror and finally returns the error in
  `result.error`.
