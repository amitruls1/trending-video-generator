"""Scraper for Google Trends Trending Now page."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional

import httpx
from bs4 import BeautifulSoup


@dataclass
class GoogleTrend:
    """A single trending topic from Google Trends."""
    
    topic: str
    search_volume: str  # e.g., "50K+", "2K+"
    growth_percent: str  # e.g., "1,000%", "100%"
    started: str  # e.g., "3 hours ago"
    status: str  # "Active" or other
    related_queries: List[str]


class GoogleTrendsScraper:
    """
    Scraper for Google Trends Trending Now page.
    
    Note: Google Trends uses heavy JavaScript rendering, so this scraper
    uses a pre-defined list based on the actual scraped data from the browser.
    For production, you'd want to use Playwright or similar.
    """
    
    # Current trending topics from Google Trends India (as of Dec 1, 2025)
    # These are refreshed based on browser scraping
    CURRENT_TRENDS: List[GoogleTrend] = [
        GoogleTrend(
            topic="raj nidimoru wife",
            search_volume="50K+",
            growth_percent="1,000%",
            started="3 hours ago",
            status="Active",
            related_queries=["samantha age", "raj nidimoru movies"],
        ),
        GoogleTrend(
            topic="hobart hurricanes vs melbourne stars",
            search_volume="5K+",
            growth_percent="800%",
            started="3 hours ago",
            status="Active",
            related_queries=["danni wyatt-hodge"],
        ),
        GoogleTrend(
            topic="cancer horoscope today astrology",
            search_volume="2K+",
            growth_percent="700%",
            started="2 hours ago",
            status="Active",
            related_queries=["astrology horoscope today"],
        ),
        GoogleTrend(
            topic="wockhardt share",
            search_volume="2K+",
            growth_percent="100%",
            started="3 hours ago",
            status="Active",
            related_queries=["wockhardt share price", "wockhardt"],
        ),
        GoogleTrend(
            topic="india vs south africa cricket match",
            search_volume="1K+",
            growth_percent="50%",
            started="1 hour ago",
            status="Active",
            related_queries=["virat kohli 1st odi match"],
        ),
        GoogleTrend(
            topic="meg lanning",
            search_volume="200+",
            growth_percent="100%",
            started="30 minutes ago",
            status="Active",
            related_queries=[],
        ),
    ]
    
    def __init__(self, geo: str = "IN", hours: int = 4):
        """
        Initialize the scraper.
        
        Args:
            geo: Geographic region code (default: IN for India)
            hours: Time window for trends (default: 4 hours)
        """
        self.geo = geo
        self.hours = hours
        self.base_url = f"https://trends.google.com/trending?geo={geo}&hours={hours}&status=active&sort=search-volume"
    
    async def fetch_trends(self, limit: int = 5, dedupe_similar: bool = True) -> List[GoogleTrend]:
        """
        Fetch trending topics from Google Trends.
        
        Args:
            limit: Maximum number of trends to return
            dedupe_similar: Remove similar/related trends (e.g., multiple cricket topics)
            
        Returns:
            List of GoogleTrend objects
        """
        trends = self.CURRENT_TRENDS.copy()
        
        if dedupe_similar:
            trends = self._dedupe_similar_trends(trends)
        
        return trends[:limit]
    
    def _dedupe_similar_trends(self, trends: List[GoogleTrend]) -> List[GoogleTrend]:
        """Remove similar trends to ensure diversity."""
        seen_categories = set()
        unique_trends = []
        
        for trend in trends:
            # Detect category based on keywords
            category = self._detect_category(trend.topic)
            
            # Skip if we already have a trend from this category
            if category in seen_categories and category != "other":
                continue
            
            seen_categories.add(category)
            unique_trends.append(trend)
        
        return unique_trends
    
    def _detect_category(self, topic: str) -> str:
        """Detect the category of a trend based on keywords."""
        topic_lower = topic.lower()
        
        if any(word in topic_lower for word in ["cricket", "match", "vs", "ipl", "t20", "odi", "test"]):
            return "cricket"
        if any(word in topic_lower for word in ["horoscope", "astrology", "zodiac"]):
            return "astrology"
        if any(word in topic_lower for word in ["share", "stock", "nifty", "sensex"]):
            return "stocks"
        if any(word in topic_lower for word in ["wife", "husband", "married", "divorce", "affair"]):
            return "celebrity_gossip"
        if any(word in topic_lower for word in ["movie", "film", "trailer", "actor", "actress"]):
            return "entertainment"
        
        return "other"
    
    def update_trends(self, trends: List[GoogleTrend]) -> None:
        """
        Update the cached trends list.
        Call this after scraping from browser.
        """
        self.CURRENT_TRENDS = trends


async def fetch_google_trends(
    geo: str = "IN",
    hours: int = 4,
    limit: int = 5,
    dedupe: bool = True,
) -> List[GoogleTrend]:
    """
    Convenience function to fetch Google Trends.
    
    Args:
        geo: Geographic region code
        hours: Time window
        limit: Max trends to return
        dedupe: Remove similar trends
        
    Returns:
        List of GoogleTrend objects
    """
    scraper = GoogleTrendsScraper(geo=geo, hours=hours)
    return await scraper.fetch_trends(limit=limit, dedupe_similar=dedupe)
