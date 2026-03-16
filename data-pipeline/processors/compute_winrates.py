"""Compute win rate statistics from scraped match data."""

import json
from pathlib import Path
from collections import defaultdict

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    OUTPUT_DIR,
    PLAYERS_DIR,
    CHINESE_ASSOCIATIONS,
    MAINLAND_CHINA,
)
from models.schema import PlayerStats, WinRate, OpponentRecord, Match


def load_player_index() -> dict[str, dict]:
    """Load player index keyed by ID."""
    index_path = OUTPUT_DIR / "index.json"
    if not index_path.exists():
        return {}
    with open(index_path) as f:
        players = json.load(f)
    return {p["id"]: p for p in players}


def compute_win_rate(wins: int, losses: int) -> WinRate:
    """Compute win rate from wins and losses."""
    total = wins + losses
    rate = wins / total if total > 0 else 0.0
    return WinRate(wins=wins, losses=losses, rate=round(rate, 4))


def compute_player_stats(player_id: str, matches: list[Match], player_index: dict[str, dict]) -> PlayerStats:
    """Compute all win rate statistics for a player."""
    player_info = player_index.get(player_id, {})
    player_country = player_info.get("country", "")

    # Overall
    overall_wins = 0
    overall_losses = 0

    # vs Chinese / non-Chinese
    vs_chinese_wins = 0
    vs_chinese_losses = 0
    vs_non_chinese_wins = 0
    vs_non_chinese_losses = 0

    # Domestic (CTTSL)
    domestic_wins = 0
    domestic_losses = 0

    # By year
    by_year_wins: dict[str, int] = defaultdict(int)
    by_year_losses: dict[str, int] = defaultdict(int)

    # By opponent
    opponent_records: dict[str, dict] = defaultdict(lambda: {"wins": 0, "losses": 0, "name": "", "country": ""})

    for match in matches:
        is_win = match.winner_id == player_id
        opponent_id = match.player2_id if match.player1_id == player_id else match.player1_id
        opponent_name = match.player2_name if match.player1_id == player_id else match.player1_name

        # Get opponent country
        opponent_info = player_index.get(opponent_id, {})
        opponent_country = opponent_info.get("country", "")

        # Overall
        if is_win:
            overall_wins += 1
        else:
            overall_losses += 1

        # vs Chinese / non-Chinese (using mainland China association)
        if opponent_country in CHINESE_ASSOCIATIONS:
            if is_win:
                vs_chinese_wins += 1
            else:
                vs_chinese_losses += 1
        else:
            if is_win:
                vs_non_chinese_wins += 1
            else:
                vs_non_chinese_losses += 1

        # Domestic
        if match.event_type == "cttsl":
            if is_win:
                domestic_wins += 1
            else:
                domestic_losses += 1

        # By year
        year = match.date[:4] if match.date else "unknown"
        if is_win:
            by_year_wins[year] += 1
        else:
            by_year_losses[year] += 1

        # By opponent
        opp_key = opponent_id or opponent_name
        opponent_records[opp_key]["name"] = opponent_name
        opponent_records[opp_key]["country"] = opponent_country
        if is_win:
            opponent_records[opp_key]["wins"] += 1
        else:
            opponent_records[opp_key]["losses"] += 1

    # Build by_year dict
    all_years = set(by_year_wins.keys()) | set(by_year_losses.keys())
    by_year = {}
    for year in sorted(all_years):
        by_year[year] = compute_win_rate(by_year_wins[year], by_year_losses[year])

    # Build opponent records (sorted by total matches, top 20)
    opp_list = []
    for opp_key, record in opponent_records.items():
        opp_list.append(OpponentRecord(
            opponent_id=opp_key,
            opponent_name=record["name"],
            opponent_country=record["country"],
            wins=record["wins"],
            losses=record["losses"],
        ))
    opp_list.sort(key=lambda x: x.wins + x.losses, reverse=True)

    stats = PlayerStats(
        player_id=player_id,
        overall=compute_win_rate(overall_wins, overall_losses),
        vs_non_chinese=compute_win_rate(vs_non_chinese_wins, vs_non_chinese_losses),
        vs_chinese=compute_win_rate(vs_chinese_wins, vs_chinese_losses),
        by_year=by_year,
        by_opponent=opp_list[:30],  # Top 30 opponents
    )

    # Add domestic stats for Chinese players
    if player_country == MAINLAND_CHINA and (domestic_wins + domestic_losses) > 0:
        stats.domestic = compute_win_rate(domestic_wins, domestic_losses)

    return stats


def process_all_players():
    """Process win rates for all players with match data."""
    player_index = load_player_index()

    player_files = list(PLAYERS_DIR.glob("*.json"))
    print(f"Processing {len(player_files)} player files")

    for filepath in player_files:
        with open(filepath) as f:
            data = json.load(f)

        player_id = data.get("player_id", filepath.stem)
        matches = [Match(**m) for m in data.get("matches", [])]

        if not matches:
            continue

        # Load existing ranking timeline if present
        ranking_timeline = data.get("ranking_timeline", [])

        stats = compute_player_stats(player_id, matches, player_index)
        stats.matches = matches
        stats.ranking_timeline = [
            __import__("models.schema", fromlist=["RankingEntry"]).RankingEntry(**r)
            for r in ranking_timeline
        ]

        # Save updated stats
        with open(filepath, "w") as f:
            json.dump(stats.model_dump(), f, indent=2)

        print(f"  {player_id}: {stats.overall.wins}W-{stats.overall.losses}L ({stats.overall.rate:.1%})")

    print("Done processing win rates")


if __name__ == "__main__":
    process_all_players()
