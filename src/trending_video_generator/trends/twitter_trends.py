"""Twitter/X trending topics fetcher."""

from __future__ import annotations

import os

import httpx

from .base import Trend, TrendFetcher

TWITTER_TRENDS_URL = "https://api.twitter.com/1.1/trends/place.json"
WOEID_WORLDWIDE = 1  # Yahoo WOEID for worldwide


class TwitterTrendsFetcher(TrendFetcher):
    """Fetch trending topics from Twitter/X API v1.1."""

    source_name = "twitter"

    def __init__(self) -> None:
        self.bearer_token = os.getenv("TWITTER_BEARER_TOKEN")

    async def fetch(self, limit: int = 10) -> list[Trend]:
        """Return up to `limit` trends from Twitter."""
        if not self.bearer_token:
            # No token → return empty; agent will rely on other sources
            return []

        headers = {"Authorization": f"Bearer {self.bearer_token}"}
        params = {"id": WOEID_WORLDWIDE}

        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(TWITTER_TRENDS_URL, headers=headers, params=params)
            if resp.status_code == 429:
                # Rate limited
                return []
            resp.raise_for_status()
            data = resp.json()

        trends: list[Trend] = []
        trend_list = data[0].get("trends", []) if data else []
        for item in trend_list[:limit]:
            tweet_volume = item.get("tweet_volume") or 0
            trends.append(
                Trend(
                    keyword=item.get("name", ""),
                    source=self.source_name,
                    search_volume=tweet_volume,
                    growth_rate=0.6 if tweet_volume > 50_000 else 0.4,
                    virality_score=0.7 if tweet_volume > 100_000 else 0.5,
                    raw_data=item,
                )
            )
        return trends
