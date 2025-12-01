"""Google Trends fetcher using public RSS or SerpAPI."""

from __future__ import annotations

import os
from xml.etree import ElementTree

import httpx

from .base import Trend, TrendFetcher

# Public Google Trends daily RSS (US)
GOOGLE_TRENDS_RSS = "https://trends.google.com/trending/rss?geo=US"


class GoogleTrendsFetcher(TrendFetcher):
    """Fetch trending searches from Google Trends RSS feed."""

    source_name = "google"

    def __init__(self) -> None:
        self.serpapi_key = os.getenv("SERPAPI_KEY")

    async def fetch(self, limit: int = 10) -> list[Trend]:
        """Return up to `limit` trends from Google Trends."""
        # Try SerpAPI first if key is available
        if self.serpapi_key:
            return await self._fetch_serpapi(limit)
        return await self._fetch_rss(limit)

    async def _fetch_rss(self, limit: int) -> list[Trend]:
        """Fallback: parse the public RSS feed."""
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(GOOGLE_TRENDS_RSS)
            resp.raise_for_status()

        root = ElementTree.fromstring(resp.text)
        trends: list[Trend] = []
        for idx, item in enumerate(root.findall(".//item")):
            if idx >= limit:
                break
            title = item.findtext("title", "")
            traffic = item.findtext("{https://trends.google.com/trending/rss}approx_traffic", "0")
            volume = int(traffic.replace(",", "").replace("+", "") or 0)
            trends.append(
                Trend(
                    keyword=title,
                    source=self.source_name,
                    search_volume=volume,
                    growth_rate=0.5,  # RSS doesn't give growth; default mid
                    virality_score=0.5,
                )
            )
        return trends

    async def _fetch_serpapi(self, limit: int) -> list[Trend]:
        """Use SerpAPI Google Trends endpoint."""
        url = "https://serpapi.com/search.json"
        params = {
            "engine": "google_trends_trending_now",
            "geo": "US",
            "api_key": self.serpapi_key,
        }
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

        trends: list[Trend] = []
        for item in data.get("trending_searches", [])[:limit]:
            trends.append(
                Trend(
                    keyword=item.get("query", ""),
                    source=self.source_name,
                    search_volume=item.get("search_volume", 0),
                    growth_rate=0.6,
                    virality_score=0.6,
                    raw_data=item,
                )
            )
        return trends
