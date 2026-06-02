from __future__ import annotations

import re
from typing import Any

import requests

from tools._shared import TIMEOUT, err


WIKI_API = "https://{lang}.wikipedia.org/w/api.php"


_VI_CHARS = re.compile(r"[ăâđêôơưĂÂĐÊÔƠƯáàảãạằẳẵặắấầẩẫậéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵÁÀẢÃẠẰẲẴẶẮẤẦẨẪẬÉÈẺẼẠẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ]")


def _detect_lang(query: str) -> str:
    return "vi" if _VI_CHARS.search(query or "") else "en"


def _wiki_get(params: dict[str, Any], lang: str) -> dict[str, Any]:
    response = requests.get(
        WIKI_API.format(lang=lang),
        params={**params, "format": "json", "formatversion": "2"},
        headers={"User-Agent": "AI20k-Day04-Research-Agent/2A202600712 (educational lab)"},
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return response.json()


def _wiki_summary(title: str, lang: str) -> str:
    try:
        response = requests.get(
            f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{title}",
            headers={"User-Agent": "AI20k-Day04-Research-Agent/2A202600712 (educational lab)"},
            timeout=TIMEOUT,
        )
        if response.status_code == 200:
            data = response.json()
            extract = data.get("extract") or ""
            if extract:
                return extract[:600]
    except Exception:
        pass
    return ""


def wikipedia_search(query: str = "", lang: str = "auto", max_results: int = 3) -> dict[str, Any]:
    try:
        max_results = max(1, min(int(max_results or 3), 10))
        effective_lang = _detect_lang(query) if (lang or "auto") == "auto" else (lang or "en")

        data = _wiki_get(
            {
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srlimit": max_results,
                "srprop": "snippet|titlesnippet",
                "redirects": 1,
            },
            effective_lang,
        )
        hits = (data.get("query") or {}).get("search") or []
        items: list[dict[str, Any]] = []
        for hit in hits:
            title = (hit.get("title") or "").strip()
            if not title:
                continue
            snippet = (hit.get("snippet") or "").replace("<span class=\"searchmatch\">", "").replace("</span>", "")
            snippet = re.sub(r"<[^>]+>", "", snippet).strip()
            if not snippet:
                snippet = _wiki_summary(title.replace(" ", "_"), effective_lang)
            url = f"https://{effective_lang}.wikipedia.org/wiki/{title.replace(' ', '_')}"
            items.append({
                "title": title,
                "summary": snippet[:600],
                "url": url,
                "source": "wikipedia.org",
                "lang": effective_lang,
            })
            if len(items) >= max_results:
                break

        return {
            "tool": "wikipedia",
            "query": query,
            "lang": effective_lang,
            "items": items,
            "api": "mediawiki action=query list=search",
        }
    except Exception as exc:
        return err("wikipedia", exc)
