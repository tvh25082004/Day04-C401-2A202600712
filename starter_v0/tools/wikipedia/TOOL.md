---
name: wikipedia
track: bonus
kind: live_api
provider: Wikipedia REST API (MediaWiki action API)
requires_env: []
inputs: [query, lang, max_results]
outputs: [tool, query, lang, items]
side_effect: false
---
# wikipedia

Searches Wikipedia and returns short summaries + canonical URLs.

Use when the user asks for **encyclopedic / general knowledge** that lives
on Wikipedia (people, places, concepts, historical events, definitions).
This is complementary to `lookup`: `wikipedia` is for stable facts,
`lookup` is for live news.

If the query is in Vietnamese, the tool automatically tries the
Vietnamese Wikipedia first and falls back to English.

## Returns

```json
{
  "tool": "wikipedia",
  "query": "...",
  "lang": "vi",
  "items": [
    {"title": "...", "summary": "...", "url": "...", "source": "wikipedia.org", "lang": "vi"}
  ]
}
```
