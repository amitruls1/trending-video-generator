"""Pydantic models for structured output."""

from __future__ import annotations

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class YouTubeMetadata(BaseModel):
    """YouTube video metadata for upload."""
    
    title: str = Field(..., description="Viral, SEO-optimized YouTube title (max 100 chars).")
    description: str = Field(..., description="Full YouTube description with hooks and CTAs.")
    tags: List[str] = Field(default_factory=list, description="YouTube tags for SEO.")
    hashtags: List[str] = Field(default_factory=list, description="Hashtags to include in description.")
    category: str = Field(default="Entertainment", description="YouTube category.")


class VideoPackage(BaseModel):
    """Single video content package returned by the agent (MVP)."""

    topic: str = Field(..., description="Trending topic or keyword.")
    search_volume: Optional[str] = Field(None, description="Search volume from Google Trends.")
    trend_growth: Optional[str] = Field(None, description="Trend growth percentage.")
    veo3_prompt: str = Field(..., description="Full Veo 3 cinematic prompt for 30-second video.")
    
    # YouTube metadata
    youtube: Optional[YouTubeMetadata] = Field(None, description="YouTube upload metadata.")
    
    # Legacy fields (for backward compatibility)
    script: Optional[str] = Field(None, description="[UPCOMING] 10–20 sec short-form script.")
    title: Optional[str] = Field(None, description="[UPCOMING] Viral, SEO-optimized YouTube title.")
    description: Optional[str] = Field(None, description="[UPCOMING] YouTube description.")
    hashtags: Optional[List[str]] = Field(None, description="[UPCOMING] Hashtags for social media.")
    thumbnail_prompts: Optional[List[str]] = Field(None, description="[UPCOMING] Image prompts for thumbnails.")


class PipelineOutput(BaseModel):
    """Output from the full trending video pipeline."""
    
    generated_at: str = Field(..., description="ISO timestamp when generated.")
    source: str = Field(default="Google Trends India", description="Data source.")
    geo: str = Field(default="IN", description="Geographic region.")
    videos: List[VideoPackage] = Field(default_factory=list, description="Generated video packages.")
    output_folder: Optional[str] = Field(None, description="Folder where files are saved.")


class AgentOutput(BaseModel):
    """Top-level output containing multiple video packages."""

    videos: List[VideoPackage]
    
    # Upcoming features flags
    features_upcoming: List[str] = Field(
        default=[
            "script_generation",
            "metadata_generation", 
            "video_generation_via_veo3_api",
            "auto_upload_to_youtube",
            "auto_upload_to_instagram",
        ],
        description="Features planned for future releases.",
    )
