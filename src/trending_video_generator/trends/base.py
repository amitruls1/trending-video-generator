"""Base classes for trend fetching."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class Trend:
    """Represents a single trending topic."""

    keyword: str
    source: str  # e.g., "google", "youtube", "twitter", "instagram"
    search_volume: int = 0  # relative or absolute
    growth_rate: float = 0.0  # percentage growth
    virality_score: float = 0.0  # 0–1 composite score
    raw_data: dict = field(default_factory=dict)

    @property
    def rank_score(self) -> float:
        """Composite ranking score used for sorting."""
        # Weighted combination: 40% volume, 30% growth, 30% virality
        normalized_volume = min(self.search_volume / 100_000, 1.0)
        return 0.4 * normalized_volume + 0.3 * self.growth_rate + 0.3 * self.virality_score


class TrendFetcher(ABC):
    """Abstract base class for trend fetchers."""

    source_name: str = "unknown"

    @abstractmethod
    async def fetch(self, limit: int = 10) -> list[Trend]:
        """Fetch trending topics. Implement in subclass."""
        ...
