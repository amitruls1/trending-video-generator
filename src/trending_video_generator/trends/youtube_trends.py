"""YouTube trending searches fetcher."""

from __future__ import annotations

import httpx

from .base import Trend, TrendFetcher

# Unofficial endpoint for YouTube search suggestions (autocomplete)
YT_SUGGEST_URL = "https://suggestqueries-clients6.youtube.com/complete/search"


class YouTubeTrendsFetcher(TrendFetcher):
    """Fetch trending/popular search queries from YouTube suggestions."""

    source_name = "youtube"

    async def fetch(self, limit: int = 10) -> list[Trend]:
        """Return trending-ish queries by probing popular seed keywords."""
        seed_keywords = ["trending", "viral", "new", "2024", "shorts", "challenge"]
        trends: list[Trend] = []
        seen: set[str] = set()

        async with httpx.AsyncClient(timeout=10) as client:
            for seed in seed_keywords:
                if len(trends) >= limit:
                    break
                params = {
                    "client": "youtube",
                    "ds": "yt",
                    "q": seed,
                }
                try:
                    resp = await client.get(YT_SUGGEST_URL, params=params)
                    resp.raise_for_status()
                    # Response is JSONP-like; extract JSON array
                    text = resp.text
                    start = text.find("[")
                    end = text.rfind("]") + 1
                    import json

                    data = json.loads(text[start:end])
                    suggestions = data[1] if len(data) > 1 else []
                    for sug in suggestions:
                        kw = sug[0] if isinstance(sug, list) else sug
                        if kw and kw not in seen:
                            seen.add(kw)
                            trends.append(
                                Trend(
                                    keyword=kw,
                                    source=self.source_name,
                                    search_volume=50_000,  # placeholder
                                    growth_rate=0.5,
                                    virality_score=0.5,
                                )
                            )
                            if len(trends) >= limit:
                                break
                except httpx.HTTPError:
                    continue
        return trends
