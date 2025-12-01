"""Main agent orchestrator: fetch trends → generate Veo 3 prompts → output JSON."""

from __future__ import annotations

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .models import AgentOutput, VideoPackage
from .trends import aggregate_trends
from .generator import generate_veo3_prompt

console = Console()


async def run_agent(top_n: int = 3) -> AgentOutput:
    """
    Execute the MVP agent pipeline:
    1. Fetch and rank trending topics from multiple sources.
    2. Generate Veo 3 prompts for each topic.
    3. Return structured JSON output.
    
    Upcoming features (v2):
    - Script generation
    - Metadata generation (titles, descriptions, hashtags)
    - Direct video generation via Veo 3 API
    - Auto-upload to YouTube/Instagram
    """
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        # Step 1: Fetch trends
        task = progress.add_task("Fetching trending topics...", total=None)
        trends = await aggregate_trends(top_n=top_n)
        progress.update(task, description=f"Found {len(trends)} trends")
        progress.remove_task(task)

        if not trends:
            console.print("[yellow]No trends found. Using fallback topics.[/yellow]")
            from .trends.base import Trend

            trends = [
                Trend(keyword="AI tools 2024", source="fallback", search_volume=100_000),
                Trend(keyword="productivity hacks", source="fallback", search_volume=80_000),
                Trend(keyword="viral challenge", source="fallback", search_volume=90_000),
            ][:top_n]

        videos: list[VideoPackage] = []

        for trend in trends:
            topic = trend.keyword
            task = progress.add_task(f"Generating Veo 3 prompt: {topic}", total=None)

            # Generate Veo 3 prompt using Gemini
            veo_prompt = await generate_veo3_prompt(topic)

            video = VideoPackage(
                topic=topic,
                veo3_prompt=veo_prompt,
                # Upcoming features will populate these:
                # script=...,
                # title=...,
                # description=...,
                # hashtags=...,
                # thumbnail_prompts=...,
            )
            videos.append(video)
            progress.remove_task(task)

    return AgentOutput(videos=videos)
