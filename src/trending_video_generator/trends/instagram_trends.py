"""Instagram hashtag trends fetcher (via RapidAPI or scraping)."""

from __future__ import annotations

import os

import httpx

from .base import Trend, TrendFetcher

# Example RapidAPI endpoint for Instagram hashtags (replace with actual)
RAPIDAPI_HOST = "instagram-scraper-api2.p.rapidapi.com"
RAPIDAPI_URL = f"https://{RAPIDAPI_HOST}/v1/hashtag_info"


class InstagramTrendsFetcher(TrendFetcher):
    """Fetch popular Instagram hashtags."""

    source_name = "instagram"

    def __init__(self) -> None:
        self.rapidapi_key = os.getenv("RAPIDAPI_KEY")

    async def fetch(self, limit: int = 10) -> list[Trend]:
        """Return up to `limit` hashtag trends."""
        if not self.rapidapi_key:
            # Fallback: return curated popular hashtags
            return self._fallback_hashtags(limit)

        # Probe a set of seed hashtags
        seeds = ["viral", "trending", "fyp", "reels", "explore", "instagood", "love"]
        trends: list[Trend] = []

        headers = {
            "X-RapidAPI-Key": self.rapidapi_key,
            "X-RapidAPI-Host": RAPIDAPI_HOST,
        }

        async with httpx.AsyncClient(timeout=15) as client:
            for tag in seeds:
                if len(trends) >= limit:
                    break
                try:
                    resp = await client.get(
                        RAPIDAPI_URL, headers=headers, params={"hashtag": tag}
                    )
                    if resp.status_code != 200:
                        continue
                    data = resp.json()
                    media_count = data.get("media_count", 0)
                    trends.append(
                        Trend(
                            keyword=f"#{tag}",
                            source=self.source_name,
                            search_volume=media_count,
                            growth_rate=0.5,
                            virality_score=min(media_count / 1_000_000_000, 1.0),
                            raw_data=data,
                        )
                    )
                except httpx.HTTPError:
                    continue
        return trends

    def _fallback_hashtags(self, limit: int) -> list[Trend]:
        """Return a static list of content-focused topics (not generic hashtags)."""
        # Use actual content topics instead of generic hashtags for better prompt generation
        popular = [
            "morning routine tips",
            "home workout motivation",
            "coffee art tutorial",
            "sunset photography",
            "street food discovery",
            "minimalist lifestyle",
            "plant care tips",
            "urban exploration",
            "cooking hacks",
            "travel destinations",
        ]
        return [
            Trend(
                keyword=tag,
                source=self.source_name,
                search_volume=500_000,
                growth_rate=0.4,
                virality_score=0.5,
            )
            for tag in popular[:limit]
        ]
