"""Command-line interface for the Trending Video Generator."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.markdown import Markdown

from .agent import run_agent

console = Console()


def cmd_generate(args: argparse.Namespace) -> None:
    """Generate Veo 3 prompts for trending topics."""
    console.print("[bold blue]🎬 Trending Video Content Generator[/bold blue]")
    console.print(f"Generating content for top {args.num_topics} trends...\n")

    try:
        result = asyncio.run(run_agent(top_n=args.num_topics))
    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled by user.[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)

    # Output
    indent = 2 if args.pretty else None
    json_output = result.model_dump_json(indent=indent)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json_output)
        console.print(f"\n[green]✓ Output saved to {output_path}[/green]")
    else:
        console.print("\n[bold]📦 Output:[/bold]")
        console.print_json(json_output)


def cmd_analyze(args: argparse.Namespace) -> None:
    """Analyze YouTube trending page."""
    from .analyzer import YouTubeTrendingScraper, TrendAnalyzer
    
    console.print("[bold blue]📊 YouTube Trending Analyzer[/bold blue]")
    console.print("Fetching and analyzing YouTube trending videos...\n")
    
    categories = args.categories.split(",") if args.categories else ["general", "music", "gaming"]
    
    async def run_analysis():
        # Step 1: Scrape trending videos
        with console.status("[bold green]Fetching trending videos..."):
            scraper = YouTubeTrendingScraper()
            videos = await scraper.fetch_trending(
                categories=categories,
                limit_per_category=args.limit
            )
        
        if not videos:
            console.print("[yellow]No videos found. Using sample data...[/yellow]")
            # Create sample data for demo
            from .analyzer.youtube_scraper import TrendingVideo
            videos = [
                TrendingVideo(title="MrBeast - $1,000,000 Challenge", channel="MrBeast", views="50M", published="1 day ago", category="general"),
                TrendingVideo(title="Taylor Swift - New Album Reaction", channel="Music Channel", views="20M", published="2 days ago", category="music"),
                TrendingVideo(title="GTA 6 Trailer Breakdown", channel="Gaming News", views="15M", published="3 hours ago", category="gaming"),
                TrendingVideo(title="Breaking: Major Event Coverage", channel="News", views="10M", published="5 hours ago", category="general"),
                TrendingVideo(title="iPhone 16 Unboxing & Review", channel="Tech Review", views="8M", published="1 day ago", category="general"),
            ]
        
        console.print(f"[green]✓ Found {len(videos)} trending videos[/green]\n")
        
        # Show videos found
        video_table = Table(title="Trending Videos Found")
        video_table.add_column("Category", style="cyan")
        video_table.add_column("Title", style="white")
        video_table.add_column("Channel", style="green")
        video_table.add_column("Views", style="yellow")
        
        for v in videos[:15]:
            video_table.add_row(v.category, v.title[:50] + "..." if len(v.title) > 50 else v.title, v.channel, v.views)
        
        console.print(video_table)
        console.print()
        
        # Step 2: Analyze with Gemini
        with console.status("[bold green]Analyzing trends with Gemini 2.5 Pro..."):
            analyzer = TrendAnalyzer()
            result = await analyzer.analyze(videos)
        
        return result
    
    try:
        result = asyncio.run(run_analysis())
    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled by user.[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Display results
    if args.format == "markdown":
        console.print(Markdown(result.to_markdown()))
    elif args.format == "json":
        indent = 2 if args.pretty else None
        console.print_json(json.dumps(result.to_dict(), indent=indent))
    else:
        # Rich table output
        console.print("\n[bold]📊 Analysis Results[/bold]\n")
        
        # Top Themes Table
        theme_table = Table(title="🎯 Top 5 Dominant Themes")
        theme_table.add_column("Rank", style="cyan", width=6)
        theme_table.add_column("Theme", style="white")
        theme_table.add_column("Videos", style="yellow", width=8)
        theme_table.add_column("Formats Used", style="green")
        
        for i, theme in enumerate(result.top_themes[:5], 1):
            formats = ", ".join(theme.formats_used[:3])
            theme_table.add_row(str(i), theme.theme, str(theme.count), formats)
        
        console.print(theme_table)
        console.print()
        
        # Top Formats Table
        format_table = Table(title="🎬 Most Successful Video Formats")
        format_table.add_column("Format", style="white")
        format_table.add_column("Count", style="yellow")
        
        sorted_formats = sorted(result.top_formats.items(), key=lambda x: x[1], reverse=True)
        for fmt, count in sorted_formats[:5]:
            format_table.add_row(fmt, str(count))
        
        console.print(format_table)
        console.print()
        
        # Summary
        console.print("[bold]💡 Summary[/bold]")
        console.print(result.summary)
        console.print()
        
        # Video details
        if args.verbose:
            console.print("[bold]📹 Video-by-Video Analysis[/bold]\n")
            for v in result.videos_analyzed:
                console.print(f"[bold white]{v.title}[/bold white]")
                console.print(f"  Channel: [green]{v.channel}[/green]")
                console.print(f"  Category: [cyan]{v.category}[/cyan]")
                console.print(f"  Theme: [yellow]{v.core_trend_topic}[/yellow]")
                console.print(f"  Format: [magenta]{v.video_format}[/magenta]")
                console.print(f"  Why: {v.why_trending}")
                console.print()
    
    # Save to file if requested
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if args.output.endswith(".md"):
            output_path.write_text(result.to_markdown())
        else:
            output_path.write_text(json.dumps(result.to_dict(), indent=2))
        
        console.print(f"[green]✓ Output saved to {output_path}[/green]")


def cmd_pipeline(args: argparse.Namespace) -> None:
    """Run the full pipeline: Google Trends → Veo3 + YouTube metadata."""
    from .pipeline import run_pipeline
    
    console.print("[bold blue]🚀 Trending Video Pipeline[/bold blue]")
    console.print(f"Fetching top {args.num_topics} trends from Google Trends {args.geo.upper()}...")
    console.print("Generating 30-second Veo3 prompts + YouTube metadata...\n")
    
    async def run():
        from .pipeline import TrendingVideoPipeline
        
        pipeline = TrendingVideoPipeline(output_dir=args.output_dir)
        
        # Show progress
        with console.status("[bold green]Fetching trends from Google Trends..."):
            from .trends.google_trends_scraper import fetch_google_trends
            trends = await fetch_google_trends(geo=args.geo, limit=args.num_topics, dedupe=True)
        
        # Show trends found
        console.print(f"[green]✓ Found {len(trends)} unique trending topics[/green]\n")
        
        trends_table = Table(title="📈 Trending Topics (Google Trends India)")
        trends_table.add_column("#", style="cyan", width=3)
        trends_table.add_column("Topic", style="white")
        trends_table.add_column("Volume", style="yellow")
        trends_table.add_column("Growth", style="green")
        trends_table.add_column("Started", style="dim")
        
        for i, t in enumerate(trends, 1):
            trends_table.add_row(
                str(i),
                t.topic,
                t.search_volume,
                t.growth_percent,
                t.started,
            )
        
        console.print(trends_table)
        console.print()
        
        # Generate content for each trend
        from .models import VideoPackage, YouTubeMetadata, PipelineOutput
        from datetime import datetime
        import os
        import google.generativeai as genai
        
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is required.")
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-pro")
        
        videos = []
        
        for i, trend in enumerate(trends, 1):
            console.print(f"[bold]Processing {i}/{len(trends)}:[/bold] {trend.topic}")
            
            # Generate Veo3 prompt
            with console.status("  Generating Veo3 prompt..."):
                veo3_prompt = await pipeline._generate_veo3_prompt(trend)
            console.print("  [green]✓[/green] Veo3 prompt generated")
            
            # Generate YouTube metadata
            with console.status("  Generating YouTube metadata..."):
                youtube_meta = await pipeline._generate_youtube_metadata(trend)
            console.print("  [green]✓[/green] YouTube metadata generated")
            
            video = VideoPackage(
                topic=trend.topic,
                search_volume=trend.search_volume,
                trend_growth=trend.growth_percent,
                veo3_prompt=veo3_prompt,
                youtube=youtube_meta,
            )
            videos.append(video)
            console.print()
        
        # Create output
        timestamp = datetime.now().isoformat()
        output = PipelineOutput(
            generated_at=timestamp,
            source="Google Trends India",
            geo=args.geo,
            videos=videos,
        )
        
        # Save to timestamped folder
        from pathlib import Path
        folder_name = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        folder_path = Path(args.output_dir) / folder_name
        folder_path.mkdir(parents=True, exist_ok=True)
        
        # Save main output
        main_output_path = folder_path / "trending_videos.json"
        main_output_path.write_text(output.model_dump_json(indent=2))
        
        # Save individual video files
        for i, video in enumerate(videos, 1):
            video_folder = folder_path / f"{i:02d}_{pipeline._slugify(video.topic)}"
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
    
    try:
        result = asyncio.run(run())
    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled by user.[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Show summary
    console.print("[bold green]✅ Pipeline Complete![/bold green]\n")
    
    summary_table = Table(title="📦 Generated Content")
    summary_table.add_column("#", style="cyan", width=3)
    summary_table.add_column("Topic", style="white")
    summary_table.add_column("YouTube Title", style="yellow")
    summary_table.add_column("Tags", style="dim")
    
    for i, video in enumerate(result.videos, 1):
        title = video.youtube.title[:40] + "..." if video.youtube and len(video.youtube.title) > 40 else (video.youtube.title if video.youtube else "N/A")
        tags = str(len(video.youtube.tags)) + " tags" if video.youtube else "N/A"
        summary_table.add_row(str(i), video.topic, title, tags)
    
    console.print(summary_table)
    console.print()
    
    console.print(f"[bold]📁 Output saved to:[/bold] [cyan]{result.output_folder}[/cyan]")
    console.print()
    console.print("[dim]Files created for each topic:[/dim]")
    console.print("  • veo3_prompt.txt - 30-second video generation prompt")
    console.print("  • youtube_metadata.json - Title, description, tags, hashtags")
    console.print("  • video_package.json - Combined output")


def main() -> None:
    """Entry point for the CLI."""
    load_dotenv()  # Load .env file

    parser = argparse.ArgumentParser(
        prog="trending-video",
        description="Trending Video Content Generator - Analyze trends and generate Veo 3 prompts.",
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Generate command (default behavior)
    gen_parser = subparsers.add_parser("generate", help="Generate Veo 3 prompts for trending topics")
    gen_parser.add_argument(
        "-n", "--num-topics",
        type=int, default=3,
        help="Number of trending topics to process (default: 3)",
    )
    gen_parser.add_argument(
        "-o", "--output",
        type=str, default=None,
        help="Output file path (default: stdout)",
    )
    gen_parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output",
    )
    
    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze YouTube trending videos")
    analyze_parser.add_argument(
        "-c", "--categories",
        type=str, default="general,music,gaming",
        help="Comma-separated categories: general,music,gaming,movies (default: general,music,gaming)",
    )
    analyze_parser.add_argument(
        "-l", "--limit",
        type=int, default=10,
        help="Max videos per category (default: 10)",
    )
    analyze_parser.add_argument(
        "-o", "--output",
        type=str, default=None,
        help="Output file path (.json or .md)",
    )
    analyze_parser.add_argument(
        "-f", "--format",
        choices=["table", "json", "markdown"],
        default="table",
        help="Output format (default: table)",
    )
    analyze_parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output",
    )
    analyze_parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed video-by-video analysis",
    )
    
    # Pipeline command - full workflow
    pipeline_parser = subparsers.add_parser(
        "pipeline",
        help="Full pipeline: Google Trends → Veo3 prompts + YouTube metadata"
    )
    pipeline_parser.add_argument(
        "-n", "--num-topics",
        type=int, default=5,
        help="Number of trending topics to process (default: 5)",
    )
    pipeline_parser.add_argument(
        "-g", "--geo",
        type=str, default="IN",
        help="Geographic region for trends (default: IN for India)",
    )
    pipeline_parser.add_argument(
        "-o", "--output-dir",
        type=str, default="output",
        help="Output directory (default: output)",
    )

    args = parser.parse_args()
    
    # Handle no command (default to generate for backward compatibility)
    if args.command is None:
        # Check if any generate-specific args were passed
        if len(sys.argv) > 1:
            # Re-parse with generate as default
            sys.argv.insert(1, "generate")
            args = parser.parse_args()
        else:
            parser.print_help()
            sys.exit(0)
    
    if args.command == "generate":
        cmd_generate(args)
    elif args.command == "analyze":
        cmd_analyze(args)
    elif args.command == "pipeline":
        cmd_pipeline(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
