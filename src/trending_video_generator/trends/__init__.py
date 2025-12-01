"""Trend fetching modules."""

from .base import Trend, TrendFetcher
from .google_trends import GoogleTrendsFetcher
from .youtube_trends import YouTubeTrendsFetcher
from .twitter_trends import TwitterTrendsFetcher
from .instagram_trends import InstagramTrendsFetcher
from .aggregator import aggregate_trends

__all__ = [
    "Trend",
    "TrendFetcher",
    "GoogleTrendsFetcher",
    "YouTubeTrendsFetcher",
    "TwitterTrendsFetcher",
    "InstagramTrendsFetcher",
    "aggregate_trends",
]
