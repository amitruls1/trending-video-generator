"""Tests for Pydantic models."""

from trending_video_generator.models import VideoPackage, AgentOutput


def test_video_package_mvp():
    """Test VideoPackage model with MVP fields only."""
    pkg = VideoPackage(
        topic="Test Topic",
        veo3_prompt="Create a cinematic video...",
    )
    assert pkg.topic == "Test Topic"
    assert "cinematic" in pkg.veo3_prompt
    # Upcoming fields should be None
    assert pkg.script is None
    assert pkg.title is None
    assert pkg.hashtags is None


def test_video_package_full():
    """Test VideoPackage model with all fields (future-ready)."""
    pkg = VideoPackage(
        topic="Test Topic",
        veo3_prompt="Create a cinematic video...",
        script="HOOK: Wow!",
        title="Amazing Video",
        description="Test description.",
        hashtags=["#test", "#viral"],
        thumbnail_prompts=["A colorful thumbnail"],
    )
    assert pkg.topic == "Test Topic"
    assert len(pkg.hashtags) == 2


def test_agent_output_serialization():
    """Test AgentOutput JSON serialization with upcoming features."""
    output = AgentOutput(
        videos=[
            VideoPackage(
                topic="Topic 1",
                veo3_prompt="Prompt 1",
            )
        ]
    )
    json_str = output.model_dump_json()
    assert "Topic 1" in json_str
    assert "videos" in json_str
    assert "features_upcoming" in json_str
    assert "video_generation_via_veo3_api" in json_str
