"""Aggregate and rank trends from multiple sources."""

from __future__ import annotations

import asyncio

from .base import Trend, TrendFetcher
from .google_trends import GoogleTrendsFetcher
from .youtube_trends import YouTubeTrendsFetcher
from .twitter_trends import TwitterTrendsFetcher
from .instagram_trends import InstagramTrendsFetcher


async def aggregate_trends(top_n: int = 3) -> list[Trend]:
    """
    Fetch trends from all sources concurrently, dedupe, rank, and return top N.

    Ranking formula (per Trend.rank_score):
        0.4 * normalized_volume + 0.3 * growth_rate + 0.3 * virality_score
    """
    fetchers: list[TrendFetcher] = [
        GoogleTrendsFetcher(),
        YouTubeTrendsFetcher(),
        TwitterTrendsFetcher(),
        InstagramTrendsFetcher(),
    ]

    # Fetch from all sources in parallel
    results = await asyncio.gather(
        *(f.fetch(limit=10) for f in fetchers), return_exceptions=True
    )

    all_trends: list[Trend] = []
    for res in results:
        if isinstance(res, list):
            all_trends.extend(res)
        # Skip exceptions silently (source may be unavailable)

    # Deduplicate by lowercase keyword
    seen: dict[str, Trend] = {}
    for t in all_trends:
        key = t.keyword.lower().strip("#")
        if key not in seen or t.rank_score > seen[key].rank_score:
            seen[key] = t

    unique = list(seen.values())

    # Sort descending by rank_score
    unique.sort(key=lambda t: t.rank_score, reverse=True)

    return unique[:top_n]
