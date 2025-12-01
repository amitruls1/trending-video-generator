"""
Full pipeline: Google Trends → Veo3 Prompts + YouTube Metadata.

This module orchestrates:
1. Fetching trending topics from Google Trends India
2. Generating 30-second Veo3 video prompts for each topic
3. Generating YouTube metadata (title, description, tags, hashtags)
4. Saving outputs to timestamped folders
"""

from __future__ import annotations

import os
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import google.generativeai as genai

from .models import VideoPackage, YouTubeMetadata, PipelineOutput
from .trends.google_trends_scraper import GoogleTrend, fetch_google_trends


# Prompt template for 30-second cinematic video
VEO3_30S_PROMPT_TEMPLATE = """\
You are an expert at creating prompts for Google Veo 3 AI video generation.

Create a detailed Veo 3 prompt for a **30-second cinematic vertical video** about this trending topic:

**Topic:** {topic}
**Context:** {context}
**Search Volume:** {search_volume} (trending at {growth_percent})

The video should be:
- 30 seconds long (multiple connected scenes)
- Vertical format (9:16, 1080x1920) for YouTube Shorts/Instagram Reels
- Ultra-cinematic, visually stunning, attention-grabbing
- Designed to go viral and maximize watch time

Structure the prompt with:

1. **STYLE**: Overall visual style (cinematic, hyper-detailed, etc.)
2. **CAMERA**: Camera movements and techniques
3. **LIGHTING**: Lighting style and atmosphere
4. **SCENE BREAKDOWN**: 
   - Scene 1 (0-8s): Opening hook - MUST grab attention instantly
   - Scene 2 (8-16s): Build-up - develop the visual story
   - Scene 3 (16-24s): Climax - most visually impressive moment
   - Scene 4 (24-30s): Resolution - satisfying ending with call-to-action energy
5. **MOTION**: Particles, effects, dynamics
6. **TRANSITIONS**: How scenes connect
7. **OUTPUT**: Technical specifications

Make the visuals emotionally engaging and relevant to the trending topic.
Return ONLY the Veo 3 prompt, no explanations.
"""


YOUTUBE_METADATA_PROMPT_TEMPLATE = """\
You are a YouTube SEO expert and viral content strategist.

Create YouTube metadata for a 30-second Shorts video about this trending topic:

**Topic:** {topic}
**Context:** {context}
**Trending in:** India
**Search Volume:** {search_volume}

Generate:

1. **TITLE** (max 100 chars): 
   - Use power words, numbers, or emotional hooks
   - Include the main keyword naturally
   - Create curiosity gap
   - Examples of viral formats: "This is WHY...", "I Can't Believe...", "The Truth About..."

2. **DESCRIPTION** (500-800 chars):
   - Hook in first line (appears in preview)
   - Include main keywords naturally
   - Add 3-5 related keywords
   - Call-to-action (like, subscribe, comment)
   - Mention this is a trending topic

3. **TAGS** (10-15 tags):
   - Mix of broad and specific tags
   - Include the topic and related terms
   - Add "shorts", "viral", "trending" tags

4. **HASHTAGS** (5-8 hashtags):
   - Primary hashtag for the topic
   - #Shorts #Trending #Viral
   - Niche-specific hashtags

5. **CATEGORY**: The YouTube category (Entertainment, News, Sports, etc.)

Return as JSON:
{{
    "title": "...",
    "description": "...",
    "tags": ["tag1", "tag2", ...],
    "hashtags": ["#hashtag1", "#hashtag2", ...],
    "category": "..."
}}
"""


class TrendingVideoPipeline:
    """
    Complete pipeline for generating trending video content.
    
    Workflow:
    1. Fetch top 5 unique trends from Google Trends India
    2. Generate Veo3 30-second video prompt for each
    3. Generate YouTube metadata for each
    4. Save to timestamped folder
    """
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize the pipeline.
        
        Args:
            output_dir: Base directory for outputs
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Configure Gemini
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is required.")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.5-pro")
    
    async def run(
        self,
        num_topics: int = 5,
        geo: str = "IN",
        save: bool = True,
    ) -> PipelineOutput:
        """
        Run the full pipeline.
        
        Args:
            num_topics: Number of trending topics to process
            geo: Geographic region for trends
            save: Whether to save outputs to files
            
        Returns:
            PipelineOutput with all generated content
        """
        # 1. Fetch trends
        trends = await fetch_google_trends(geo=geo, limit=num_topics, dedupe=True)
        
        # 2. Generate content for each trend
        videos: List[VideoPackage] = []
        
        for trend in trends:
            # Generate Veo3 prompt
            veo3_prompt = await self._generate_veo3_prompt(trend)
            
            # Generate YouTube metadata
            youtube_meta = await self._generate_youtube_metadata(trend)
            
            # Create video package
            video = VideoPackage(
                topic=trend.topic,
                search_volume=trend.search_volume,
                trend_growth=trend.growth_percent,
                veo3_prompt=veo3_prompt,
                youtube=youtube_meta,
            )
            videos.append(video)
        
        # 3. Create output
        timestamp = datetime.now().isoformat()
        output = PipelineOutput(
            generated_at=timestamp,
            source="Google Trends India",
            geo=geo,
            videos=videos,
        )
        
        # 4. Save to timestamped folder
        if save:
            folder_name = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            folder_path = self.output_dir / folder_name
            folder_path.mkdir(parents=True, exist_ok=True)
            
            # Save main output
            main_output_path = folder_path / "trending_videos.json"
            main_output_path.write_text(
                output.model_dump_json(indent=2)
            )
            
            # Save individual video files
            for i, video in enumerate(videos, 1):
                video_folder = folder_path / f"{i:02d}_{self._slugify(video.topic)}"
                video_folder.mkdir(parents=True, exist_ok=True)
                
                # Save Veo3 prompt
                (video_folder / "veo3_prompt.txt").write_text(video.veo3_prompt)
                
                # Save YouTube metadata
                if video.youtube:
                    (video_folder / "youtube_metadata.json").write_text(
                        video.youtube.model_dump_json(indent=2)
                    )
                
                # Save combined
                (video_folder / "video_package.json").write_text(
                    video.model_dump_json(indent=2)
                )
            
            output.output_folder = str(folder_path)
        
        return output
    
    async def _generate_veo3_prompt(self, trend: GoogleTrend) -> str:
        """Generate a Veo3 prompt for a trending topic."""
        context = ", ".join(trend.related_queries) if trend.related_queries else "trending now"
        
        prompt = VEO3_30S_PROMPT_TEMPLATE.format(
            topic=trend.topic,
            context=context,
            search_volume=trend.search_volume,
            growth_percent=trend.growth_percent,
        )
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.8,
                    max_output_tokens=8192,
                ),
            )
            return response.text.strip()
        except Exception as e:
            print(f"[Pipeline] Error generating Veo3 prompt: {e}")
            return self._fallback_veo3_prompt(trend)
    
    async def _generate_youtube_metadata(self, trend: GoogleTrend) -> YouTubeMetadata:
        """Generate YouTube metadata for a trending topic."""
        context = ", ".join(trend.related_queries) if trend.related_queries else "trending now"
        
        prompt = YOUTUBE_METADATA_PROMPT_TEMPLATE.format(
            topic=trend.topic,
            context=context,
            search_volume=trend.search_volume,
        )
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=2048,
                    response_mime_type="application/json",
                ),
            )
            
            data = json.loads(response.text)
            return YouTubeMetadata(
                title=data.get("title", f"Trending: {trend.topic}")[:100],
                description=data.get("description", ""),
                tags=data.get("tags", []),
                hashtags=data.get("hashtags", []),
                category=data.get("category", "Entertainment"),
            )
        except Exception as e:
            print(f"[Pipeline] Error generating YouTube metadata: {e}")
            return self._fallback_youtube_metadata(trend)
    
    def _fallback_veo3_prompt(self, trend: GoogleTrend) -> str:
        """Fallback Veo3 prompt if generation fails."""
        return f"""\
Create a 1080x1920 vertical cinematic video, 30 seconds long.

STYLE:
Ultra-cinematic, hyper-detailed, smooth motion, shallow depth of field, subtle film grain, rich color grading.

CAMERA:
Dynamic sweeping camera, slow push-ins, orbiting close-ups, fast punch-zoom for emphasis.

LIGHTING:
Soft volumetric rays, dramatic contrast, warm highlights, ambient atmospheric glow.

SCENE BREAKDOWN:

Scene 1 (0-8s) - HOOK:
Open with a visually striking moment related to "{trend.topic}". Fast motion, dramatic reveal. Grab attention immediately.

Scene 2 (8-16s) - BUILD:
Develop the visual story with smooth camera movements. Show related imagery and build anticipation.

Scene 3 (16-24s) - CLIMAX:
The most visually impressive moment. Maximum impact, peak emotion, stunning visuals.

Scene 4 (24-30s) - RESOLUTION:
Satisfying conclusion. End on a powerful visual that encourages engagement.

MOTION:
Add particles, dust, lens flares, dynamic foreground depth throughout.

TRANSITIONS:
Smooth morphing transitions between scenes, seamless flow.

OUTPUT:
Vertical 9:16, 1080x1920, cinematic short-form video, 30 seconds.
"""
    
    def _fallback_youtube_metadata(self, trend: GoogleTrend) -> YouTubeMetadata:
        """Fallback YouTube metadata if generation fails."""
        topic_title = trend.topic.title()
        return YouTubeMetadata(
            title=f"🔥 {topic_title} - You Won't Believe This! #Shorts",
            description=f"""🔥 {topic_title} is TRENDING right now!

Watch this viral video about {trend.topic} - the internet can't stop talking about it!

📈 This topic is trending at {trend.search_volume} searches!

Like, Subscribe, and Comment what you think! 👇

#Shorts #Trending #Viral #{topic_title.replace(' ', '')}
""",
            tags=[
                trend.topic,
                "trending",
                "viral",
                "shorts",
                "india trending",
                "breaking news",
                topic_title,
            ],
            hashtags=[
                "#Shorts",
                "#Trending",
                "#Viral",
                "#India",
                f"#{topic_title.replace(' ', '')}",
            ],
            category="Entertainment",
        )
    
    def _slugify(self, text: str) -> str:
        """Convert text to a safe folder name."""
        import re
        text = text.lower()
        text = re.sub(r'[^\w\s-]', '', text)
        text = re.sub(r'[-\s]+', '_', text)
        return text[:50]


async def run_pipeline(
    num_topics: int = 5,
    geo: str = "IN",
    output_dir: str = "output",
    save: bool = True,
) -> PipelineOutput:
    """
    Convenience function to run the full pipeline.
    
    Args:
        num_topics: Number of topics to process
        geo: Geographic region
        output_dir: Output directory
        save: Whether to save files
        
    Returns:
        PipelineOutput with all generated content
    """
    pipeline = TrendingVideoPipeline(output_dir=output_dir)
    return await pipeline.run(num_topics=num_topics, geo=geo, save=save)
