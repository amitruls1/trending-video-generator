"""YouTube Trending page scraper."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional

import httpx
from bs4 import BeautifulSoup


@dataclass
class TrendingVideo:
    """Represents a trending video from YouTube."""
    
    title: str
    channel: str
    views: str
    published: str
    description: str = ""
    category: str = "general"
    video_id: str = ""
    thumbnail_url: str = ""
    
    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "channel": self.channel,
            "views": self.views,
            "published": self.published,
            "description": self.description,
            "category": self.category,
            "video_id": self.video_id,
        }


# YouTube Trending page URLs by category
YOUTUBE_TRENDING_URLS = {
    "general": "https://www.youtube.com/feed/trending",
    "music": "https://www.youtube.com/feed/trending?bp=4gINGgt5dG1hX2NoYXJ0cw%3D%3D",
    "gaming": "https://www.youtube.com/feed/trending?bp=4gIcGhpnYW1pbmdfY29ycHVzX21vc3RfcG9wdWxhcg%3D%3D",
    "movies": "https://www.youtube.com/feed/trending?bp=4gIKGgh0cmFpbGVycw%3D%3D",
}


class YouTubeTrendingScraper:
    """Scrapes trending videos from YouTube."""
    
    def __init__(self) -> None:
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        }
    
    async def fetch_trending(
        self, 
        categories: Optional[List[str]] = None,
        limit_per_category: int = 10
    ) -> List[TrendingVideo]:
        """
        Fetch trending videos from YouTube.
        
        Args:
            categories: List of categories to fetch. Defaults to all.
            limit_per_category: Max videos per category.
            
        Returns:
            List of TrendingVideo objects.
        """
        if categories is None:
            categories = ["general", "music", "gaming"]
        
        all_videos: List[TrendingVideo] = []
        
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            for category in categories:
                url = YOUTUBE_TRENDING_URLS.get(category, YOUTUBE_TRENDING_URLS["general"])
                try:
                    videos = await self._scrape_category(client, url, category, limit_per_category)
                    all_videos.extend(videos)
                except Exception as e:
                    print(f"[YouTube Scraper] Error fetching {category}: {e}")
                    continue
        
        return all_videos
    
    async def _scrape_category(
        self, 
        client: httpx.AsyncClient, 
        url: str, 
        category: str,
        limit: int
    ) -> List[TrendingVideo]:
        """Scrape a single category page."""
        resp = await client.get(url, headers=self.headers)
        resp.raise_for_status()
        
        # YouTube uses JavaScript rendering, so we need to extract from initial data
        # The data is embedded in a script tag as ytInitialData
        html = resp.text
        
        videos = self._parse_initial_data(html, category, limit)
        
        return videos
    
    def _parse_initial_data(self, html: str, category: str, limit: int) -> List[TrendingVideo]:
        """Parse ytInitialData from the HTML."""
        videos: List[TrendingVideo] = []
        
        # Find ytInitialData JSON
        pattern = r'var ytInitialData = ({.*?});</script>'
        match = re.search(pattern, html, re.DOTALL)
        
        if not match:
            # Try alternate pattern
            pattern = r'ytInitialData\s*=\s*({.*?});'
            match = re.search(pattern, html, re.DOTALL)
        
        if not match:
            return videos
        
        import json
        try:
            data = json.loads(match.group(1))
        except json.JSONDecodeError:
            return videos
        
        # Navigate the nested structure to find video renderers
        try:
            tabs = data.get("contents", {}).get("twoColumnBrowseResultsRenderer", {}).get("tabs", [])
            
            for tab in tabs:
                tab_content = tab.get("tabRenderer", {}).get("content", {})
                section_list = tab_content.get("sectionListRenderer", {}).get("contents", [])
                
                for section in section_list:
                    items_section = section.get("itemSectionRenderer", {}).get("contents", [])
                    
                    for item in items_section:
                        shelf = item.get("shelfRenderer", {})
                        shelf_content = shelf.get("content", {})
                        
                        # Try expandedShelfContentsRenderer
                        expanded = shelf_content.get("expandedShelfContentsRenderer", {})
                        video_items = expanded.get("items", [])
                        
                        for video_item in video_items:
                            if len(videos) >= limit:
                                return videos
                            
                            renderer = video_item.get("videoRenderer", {})
                            if renderer:
                                video = self._parse_video_renderer(renderer, category)
                                if video:
                                    videos.append(video)
        except Exception:
            pass
        
        # If structured parsing fails, try a more aggressive search
        if not videos:
            videos = self._fallback_parse(html, category, limit)
        
        return videos
    
    def _parse_video_renderer(self, renderer: dict, category: str) -> Optional[TrendingVideo]:
        """Parse a videoRenderer object."""
        try:
            video_id = renderer.get("videoId", "")
            
            title_runs = renderer.get("title", {}).get("runs", [])
            title = title_runs[0].get("text", "") if title_runs else ""
            
            channel_runs = renderer.get("ownerText", {}).get("runs", [])
            channel = channel_runs[0].get("text", "") if channel_runs else ""
            
            view_count = renderer.get("viewCountText", {}).get("simpleText", "")
            if not view_count:
                view_count = renderer.get("shortViewCountText", {}).get("simpleText", "")
            
            published = renderer.get("publishedTimeText", {}).get("simpleText", "")
            
            desc_runs = renderer.get("descriptionSnippet", {}).get("runs", [])
            description = " ".join(r.get("text", "") for r in desc_runs)
            
            thumbnails = renderer.get("thumbnail", {}).get("thumbnails", [])
            thumbnail_url = thumbnails[-1].get("url", "") if thumbnails else ""
            
            if title and channel:
                return TrendingVideo(
                    title=title,
                    channel=channel,
                    views=view_count,
                    published=published,
                    description=description,
                    category=category,
                    video_id=video_id,
                    thumbnail_url=thumbnail_url,
                )
        except Exception:
            pass
        
        return None
    
    def _fallback_parse(self, html: str, category: str, limit: int) -> List[TrendingVideo]:
        """Fallback parsing using regex patterns."""
        videos: List[TrendingVideo] = []
        
        # Extract video titles and channels from the raw JSON
        title_pattern = r'"title":\s*\{"runs":\s*\[\{"text":\s*"([^"]+)"\}'
        channel_pattern = r'"ownerText":\s*\{"runs":\s*\[\{"text":\s*"([^"]+)"'
        video_id_pattern = r'"videoId":\s*"([a-zA-Z0-9_-]{11})"'
        
        titles = re.findall(title_pattern, html)
        channels = re.findall(channel_pattern, html)
        video_ids = re.findall(video_id_pattern, html)
        
        # Match them up
        seen_ids = set()
        for i, vid_id in enumerate(video_ids):
            if len(videos) >= limit:
                break
            if vid_id in seen_ids:
                continue
            seen_ids.add(vid_id)
            
            title = titles[i] if i < len(titles) else f"Video {vid_id}"
            channel = channels[i] if i < len(channels) else "Unknown"
            
            videos.append(TrendingVideo(
                title=title,
                channel=channel,
                views="",
                published="",
                description="",
                category=category,
                video_id=vid_id,
            ))
        
        return videos


async def fetch_youtube_trending(
    categories: Optional[List[str]] = None,
    limit_per_category: int = 10
) -> List[TrendingVideo]:
    """Convenience function to fetch YouTube trending videos."""
    scraper = YouTubeTrendingScraper()
    return await scraper.fetch_trending(categories, limit_per_category)
