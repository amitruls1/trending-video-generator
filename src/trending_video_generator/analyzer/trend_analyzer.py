"""Trend analyzer using Gemini to analyze YouTube trending videos."""

from __future__ import annotations

import os
import json
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

import google.generativeai as genai

from .youtube_scraper import TrendingVideo


@dataclass
class VideoAnalysis:
    """Analysis of a single video."""
    title: str
    channel: str
    category: str
    core_trend_topic: str
    video_format: str
    why_trending: str


@dataclass
class ThemeSummary:
    """Summary of a dominant theme."""
    theme: str
    count: int
    example_videos: List[str]
    formats_used: List[str]


@dataclass
class TrendAnalysisResult:
    """Complete trend analysis result."""
    videos_analyzed: List[VideoAnalysis]
    top_themes: List[ThemeSummary]
    top_formats: Dict[str, int]
    summary: str
    
    def to_dict(self) -> dict:
        return {
            "videos_analyzed": [
                {
                    "title": v.title,
                    "channel": v.channel,
                    "category": v.category,
                    "core_trend_topic": v.core_trend_topic,
                    "video_format": v.video_format,
                    "why_trending": v.why_trending,
                }
                for v in self.videos_analyzed
            ],
            "top_themes": [
                {
                    "theme": t.theme,
                    "count": t.count,
                    "example_videos": t.example_videos,
                    "formats_used": t.formats_used,
                }
                for t in self.top_themes
            ],
            "top_formats": self.top_formats,
            "summary": self.summary,
        }
    
    def to_markdown(self) -> str:
        """Generate a markdown report."""
        lines = [
            "# 📊 YouTube Trending Analysis Report",
            "",
            "## 🎯 Top 5 Dominant Themes",
            "",
            "| Rank | Theme | Videos | Formats Used |",
            "|------|-------|--------|--------------|",
        ]
        
        for i, theme in enumerate(self.top_themes[:5], 1):
            formats = ", ".join(theme.formats_used[:3])
            lines.append(f"| {i} | {theme.theme} | {theme.count} | {formats} |")
        
        lines.extend([
            "",
            "## 🎬 Most Successful Video Formats",
            "",
            "| Format | Count |",
            "|--------|-------|",
        ])
        
        sorted_formats = sorted(self.top_formats.items(), key=lambda x: x[1], reverse=True)
        for fmt, count in sorted_formats[:5]:
            lines.append(f"| {fmt} | {count} |")
        
        lines.extend([
            "",
            "## 📹 Video-by-Video Analysis",
            "",
        ])
        
        for v in self.videos_analyzed:
            lines.extend([
                f"### {v.title}",
                f"- **Channel:** {v.channel}",
                f"- **Category:** {v.category}",
                f"- **Core Theme:** {v.core_trend_topic}",
                f"- **Format:** {v.video_format}",
                f"- **Why Trending:** {v.why_trending}",
                "",
            ])
        
        lines.extend([
            "## 💡 Summary",
            "",
            self.summary,
        ])
        
        return "\n".join(lines)


ANALYSIS_PROMPT = """\
You are a YouTube Content Analyst. Analyze the following trending videos and provide insights.

For each video, identify:
1. **Core Trend Topic**: The main theme/subject driving views (e.g., "Celebrity Drama", "New Game Release", "Viral Challenge", "Breaking News", "Music Release")
2. **Video Format**: The content format (e.g., "Music Video", "Commentary", "Reaction", "Tutorial", "News Report", "Vlog", "Short", "Deep Dive", "Unboxing", "Challenge", "Interview", "Compilation")
3. **Why Trending**: Brief explanation of why this is trending

Then synthesize:
- The 5 most dominant themes across all videos
- The most successful video formats

VIDEOS TO ANALYZE:
{videos_json}

Respond in this exact JSON format:
{{
  "video_analyses": [
    {{
      "title": "exact video title",
      "core_trend_topic": "theme",
      "video_format": "format",
      "why_trending": "brief explanation"
    }}
  ],
  "top_themes": [
    {{
      "theme": "theme name",
      "count": number_of_videos,
      "example_titles": ["title1", "title2"],
      "formats_used": ["format1", "format2"]
    }}
  ],
  "top_formats": {{
    "Format Name": count
  }},
  "summary": "2-3 sentence summary of what's driving YouTube trending right now"
}}
"""


class TrendAnalyzer:
    """Analyzes trending videos using Gemini."""
    
    def __init__(self) -> None:
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is required.")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.5-pro")
    
    async def analyze(self, videos: List[TrendingVideo]) -> TrendAnalysisResult:
        """
        Analyze a list of trending videos.
        
        Args:
            videos: List of TrendingVideo objects to analyze.
            
        Returns:
            TrendAnalysisResult with complete analysis.
        """
        # Prepare video data for the prompt
        videos_data = []
        for v in videos:
            videos_data.append({
                "title": v.title,
                "channel": v.channel,
                "category": v.category,
                "views": v.views,
                "description": v.description[:200] if v.description else "",
            })
        
        videos_json = json.dumps(videos_data, indent=2)
        prompt = ANALYSIS_PROMPT.format(videos_json=videos_json)
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=4096,
                    response_mime_type="application/json",
                ),
            )
            
            result_json = json.loads(response.text)
            
        except Exception as e:
            print(f"[Trend Analyzer] Error: {e}")
            # Return a basic analysis
            return self._fallback_analysis(videos)
        
        # Build the result
        video_analyses = []
        for v in videos:
            # Find matching analysis
            analysis = next(
                (a for a in result_json.get("video_analyses", []) 
                 if a.get("title", "").lower() == v.title.lower()),
                None
            )
            
            if analysis:
                video_analyses.append(VideoAnalysis(
                    title=v.title,
                    channel=v.channel,
                    category=v.category,
                    core_trend_topic=analysis.get("core_trend_topic", "Unknown"),
                    video_format=analysis.get("video_format", "Unknown"),
                    why_trending=analysis.get("why_trending", ""),
                ))
            else:
                video_analyses.append(VideoAnalysis(
                    title=v.title,
                    channel=v.channel,
                    category=v.category,
                    core_trend_topic="General Entertainment",
                    video_format="Video",
                    why_trending="Trending content",
                ))
        
        # Build theme summaries
        top_themes = []
        for theme_data in result_json.get("top_themes", []):
            top_themes.append(ThemeSummary(
                theme=theme_data.get("theme", ""),
                count=theme_data.get("count", 0),
                example_videos=theme_data.get("example_titles", []),
                formats_used=theme_data.get("formats_used", []),
            ))
        
        return TrendAnalysisResult(
            videos_analyzed=video_analyses,
            top_themes=top_themes,
            top_formats=result_json.get("top_formats", {}),
            summary=result_json.get("summary", ""),
        )
    
    def _fallback_analysis(self, videos: List[TrendingVideo]) -> TrendAnalysisResult:
        """Create a basic analysis when AI fails."""
        video_analyses = [
            VideoAnalysis(
                title=v.title,
                channel=v.channel,
                category=v.category,
                core_trend_topic=v.category.title(),
                video_format="Video",
                why_trending="Currently trending",
            )
            for v in videos
        ]
        
        # Count categories as themes
        category_counts: Dict[str, int] = {}
        for v in videos:
            cat = v.category.title()
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        top_themes = [
            ThemeSummary(
                theme=cat,
                count=count,
                example_videos=[v.title for v in videos if v.category.title() == cat][:2],
                formats_used=["Video"],
            )
            for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        ]
        
        return TrendAnalysisResult(
            videos_analyzed=video_analyses,
            top_themes=top_themes,
            top_formats={"Video": len(videos)},
            summary="Analysis based on category distribution.",
        )


async def analyze_youtube_trends(videos: List[TrendingVideo]) -> TrendAnalysisResult:
    """Convenience function to analyze trending videos."""
    analyzer = TrendAnalyzer()
    return await analyzer.analyze(videos)
