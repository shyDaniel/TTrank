"""Pydantic models for ITTF table tennis data."""

from typing import Optional, Dict, List
from pydantic import BaseModel, Field


class Player(BaseModel):
    """Player biographical information."""
    id: str  # ITTF player ID
    name: str  # English name (LAST First format)
    name_zh: Optional[str] = None  # Chinese name (for CHN players)
    country: str  # ISO 3-letter code (CHN, JPN, GER, etc.)
    dob: Optional[str] = None  # YYYY-MM-DD
    hand: Optional[str] = None  # "R" or "L"
    highest_rank: Optional[int] = None
    current_rank: Optional[int] = None
    current_points: Optional[int] = None
    is_active: bool = True


class RankingEntry(BaseModel):
    """A single ranking snapshot for a player at a point in time."""
    player_id: str
    player_name: str
    country: str
    rank: int
    points: int
    date: str  # YYYY-MM format (monthly granularity)
    week: Optional[int] = None


class RankingSnapshot(BaseModel):
    """All rankings for a given date."""
    date: str  # YYYY-MM
    week: Optional[int] = None
    entries: List[RankingEntry] = Field(default_factory=list)


class Match(BaseModel):
    """A single match result."""
    id: Optional[str] = None
    event_name: str
    event_type: str = "international"  # "international" | "cttsl"
    date: str  # YYYY-MM-DD
    round: str = ""  # "F", "SF", "QF", "R16", "R32", "R64", "RR", "Group"
    player1_id: str
    player1_name: str
    player2_id: str
    player2_name: str
    score: str  # "4-1", "3-4" (games won by p1 - games won by p2)
    game_scores: List[str] = Field(default_factory=list)  # ["11-9", "7-11", ...]
    winner_id: str


class WinRate(BaseModel):
    """Win rate aggregate."""
    wins: int = 0
    losses: int = 0
    rate: float = 0.0  # 0.0 - 1.0


class OpponentRecord(BaseModel):
    """Head-to-head record against a specific opponent."""
    opponent_id: str
    opponent_name: str
    opponent_country: str
    wins: int = 0
    losses: int = 0


class PlayerStats(BaseModel):
    """Pre-computed statistics for a player."""
    player_id: str
    overall: WinRate = Field(default_factory=WinRate)
    vs_non_chinese: WinRate = Field(default_factory=WinRate)
    vs_chinese: WinRate = Field(default_factory=WinRate)
    domestic: Optional[WinRate] = None  # Only for CHN players
    by_year: Dict[str, WinRate] = Field(default_factory=dict)
    by_opponent: List[OpponentRecord] = Field(default_factory=list)
    ranking_timeline: List[RankingEntry] = Field(default_factory=list)
    matches: List[Match] = Field(default_factory=list)


class PlayerIndex(BaseModel):
    """Lightweight player entry for the search index."""
    id: str
    name: str
    name_zh: Optional[str] = None
    country: str
    is_active: bool = True
    highest_rank: Optional[int] = None
    current_rank: Optional[int] = None


class Meta(BaseModel):
    """Metadata about the data pipeline state."""
    last_scrape: Optional[str] = None  # ISO datetime
    ranking_coverage: str = ""  # e.g. "2001-01 to 2026-03"
    total_players: int = 0
    total_matches: int = 0
    data_version: str = "1.0"
