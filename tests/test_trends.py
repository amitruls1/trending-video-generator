"""Tests for trend fetching modules."""

import pytest
from trending_video_generator.trends.base import Trend


def test_trend_rank_score():
    """Test Trend.rank_score computation."""
    trend = Trend(
        keyword="test",
        source="test",
        search_volume=50_000,  # normalized to 0.5
        growth_rate=0.6,
        virality_score=0.8,
    )
    # 0.4 * 0.5 + 0.3 * 0.6 + 0.3 * 0.8 = 0.2 + 0.18 + 0.24 = 0.62
    assert abs(trend.rank_score - 0.62) < 0.01


def test_trend_rank_score_high_volume():
    """Test rank_score caps normalized volume at 1.0."""
    trend = Trend(
        keyword="mega",
        source="test",
        search_volume=500_000,  # would be 5.0, but capped at 1.0
        growth_rate=1.0,
        virality_score=1.0,
    )
    # 0.4 * 1.0 + 0.3 * 1.0 + 0.3 * 1.0 = 1.0
    assert trend.rank_score == 1.0
