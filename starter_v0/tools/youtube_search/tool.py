from __future__ import annotations

from typing import Any

import requests

from tools._shared import TIMEOUT, err


INVIDIOUS_INSTANCES = [
    "https://inv.nadeko.net",
    "https://yewtu.be",
    "https://invidious.fdn.fr",
    "https://iv.melmac.space",
]


def _format_length(seconds: int) -> str:
    seconds = max(0, int(seconds or 0))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def _youtube_search(query: str = "", max_results: int = 5, sort_by: str = "relevance") -> dict[str, Any]:
    last_error: Exception | None = None
    max_results = max(1, min(int(max_results or 5), 10))
    sort_by = sort_by if sort_by in {"relevance", "date", "views", "rating"} else "relevance"
    for instance in INVIDIOUS_INSTANCES:
        try:
            response = requests.get(
                f"{instance}/api/v1/search",
                params={"q": query, "type": "video", "sort_by": sort_by, "page": 1},
                headers={"User-Agent": "AI20k-Day04-Research-Agent/2A202600712 (educational lab)"},
                timeout=TIMEOUT,
            )
            response.raise_for_status()
            raw = response.json() or []
            items: list[dict[str, Any]] = []
            for entry in raw[:max_results]:
                items.append({
                    "title": entry.get("title"),
                    "channel": entry.get("author"),
                    "channel_url": entry.get("authorUrl"),
                    "length": _format_length(entry.get("lengthSeconds") or 0),
                    "length_seconds": entry.get("lengthSeconds"),
                    "views": entry.get("viewCount"),
                    "published": entry.get("publishedText") or entry.get("published"),
                    "description": (entry.get("description") or "")[:400],
                    "url": f"https://youtube.com/watch?v={entry.get('videoId')}",
                    "thumbnail": entry.get("videoThumbnails", [{}])[0].get("url") if entry.get("videoThumbnails") else None,
                })
            return {
                "tool": "youtube_search",
                "query": query,
                "sort_by": sort_by,
                "instance": instance,
                "items": items,
            }
        except Exception as exc:
            last_error = exc
            continue
    raise RuntimeError(f"All Invidious mirrors failed: {last_error}")


def youtube_search(query: str = "", max_results: int = 5, sort_by: str = "relevance") -> dict[str, Any]:
    try:
        return _youtube_search(query=query, max_results=max_results, sort_by=sort_by)
    except Exception as exc:
        return err("youtube_search", exc)
