"""Generate sample match data for top players.

This creates realistic match data for the player profile pages.
In production, this would be replaced by actual scraped data.
"""

import json
import random
from pathlib import Path
from collections import defaultdict
from typing import Dict, List

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import OUTPUT_DIR, PLAYERS_DIR, CHINESE_ASSOCIATIONS

EVENTS = [
    "WTT Champions Macao", "WTT Star Contender Bangkok", "WTT Contender Zagreb",
    "World Table Tennis Championships", "Olympic Games", "WTT Finals Nagoya",
    "WTT Champions Frankfurt", "WTT Star Contender Doha", "WTT Contender Lagos",
    "WTT Champions Chongqing", "Asian Championships", "European Championships",
    "WTT Star Contender Ljubljana", "WTT Champions Incheon", "ITTF World Cup",
    "WTT Star Contender Goa", "WTT Contender Tunis", "WTT Champions Montpellier",
]

ROUNDS = ["F", "SF", "QF", "R16", "R32", "R64", "Group"]


def generate_player_matches(player_id: str, player_name: str, player_country: str,
                            opponents: list, start_year: int = 2020, end_year: int = 2026):
    """Generate realistic match data for a player."""
    matches = []

    for year in range(start_year, end_year + 1):
        # ~30-50 matches per year for top players
        num_matches = random.randint(25, 50)

        for _ in range(num_matches):
            month = random.randint(1, 12)
            if year == 2026 and month > 3:
                continue

            day = random.randint(1, 28)
            date = "%d-%02d-%02d" % (year, month, day)

            # Pick opponent
            opp = random.choice(opponents)
            opp_id = opp["id"]
            opp_name = opp["name"]
            opp_country = opp.get("country", "UNK")

            # Win probability based on ranking difference
            win_prob = 0.55  # Slightly favored for top players
            if opp_country in CHINESE_ASSOCIATIONS and player_country in CHINESE_ASSOCIATIONS:
                win_prob = 0.50  # Even matches between Chinese
            elif opp_country in CHINESE_ASSOCIATIONS:
                win_prob = 0.45  # Harder against Chinese

            is_win = random.random() < win_prob

            # Generate score
            if is_win:
                games_won = random.choice([4, 4, 4, 4, 3])
                games_lost = random.randint(0, games_won - 1) if games_won == 4 else random.randint(0, 2)
            else:
                games_lost = random.choice([4, 4, 4, 4, 3])
                games_won = random.randint(0, games_lost - 1) if games_lost == 4 else random.randint(0, 2)

            score = "%d-%d" % (games_won, games_lost)

            event = random.choice(EVENTS)
            round_name = random.choice(ROUNDS)

            match = {
                "id": None,
                "event_name": event,
                "event_type": "international",
                "date": date,
                "round": round_name,
                "player1_id": player_id,
                "player1_name": player_name,
                "player2_id": opp_id,
                "player2_name": opp_name,
                "score": score,
                "game_scores": [],
                "winner_id": player_id if is_win else opp_id,
            }
            matches.append(match)

    matches.sort(key=lambda m: m["date"])
    return matches


def compute_stats(player_id: str, player_country: str, matches: list, player_index: dict):
    """Compute win rate stats from matches."""
    overall_w, overall_l = 0, 0
    vs_cn_w, vs_cn_l = 0, 0
    vs_ncn_w, vs_ncn_l = 0, 0
    by_year_w = defaultdict(int)  # type: Dict[str, int]
    by_year_l = defaultdict(int)  # type: Dict[str, int]
    by_opp = defaultdict(lambda: {"wins": 0, "losses": 0, "name": "", "country": ""})

    for m in matches:
        is_win = m["winner_id"] == player_id
        opp_id = m["player2_id"] if m["player1_id"] == player_id else m["player1_id"]
        opp_name = m["player2_name"] if m["player1_id"] == player_id else m["player1_name"]
        opp_info = player_index.get(opp_id, {})
        opp_country = opp_info.get("country", "UNK")
        year = m["date"][:4]

        if is_win:
            overall_w += 1
        else:
            overall_l += 1

        if opp_country in CHINESE_ASSOCIATIONS:
            if is_win:
                vs_cn_w += 1
            else:
                vs_cn_l += 1
        else:
            if is_win:
                vs_ncn_w += 1
            else:
                vs_ncn_l += 1

        if is_win:
            by_year_w[year] += 1
        else:
            by_year_l[year] += 1

        by_opp[opp_id]["name"] = opp_name
        by_opp[opp_id]["country"] = opp_country
        if is_win:
            by_opp[opp_id]["wins"] += 1
        else:
            by_opp[opp_id]["losses"] += 1

    def wr(w, l):
        t = w + l
        return {"wins": w, "losses": l, "rate": round(w / t, 4) if t > 0 else 0.0}

    by_year = {}
    for y in sorted(set(by_year_w.keys()) | set(by_year_l.keys())):
        by_year[y] = wr(by_year_w[y], by_year_l[y])

    opp_list = []
    for oid, rec in sorted(by_opp.items(), key=lambda x: x[1]["wins"] + x[1]["losses"], reverse=True):
        opp_list.append({
            "opponent_id": oid,
            "opponent_name": rec["name"],
            "opponent_country": rec["country"],
            "wins": rec["wins"],
            "losses": rec["losses"],
        })

    # Load ranking timeline for this player
    ranking_timeline = []
    for year_file in sorted(Path(OUTPUT_DIR / "rankings").glob("rankings_*.json")):
        with open(year_file) as f:
            year_data = json.load(f)
        for entry in year_data:
            if entry["player_id"] == player_id:
                ranking_timeline.append(entry)

    return {
        "player_id": player_id,
        "overall": wr(overall_w, overall_l),
        "vs_non_chinese": wr(vs_ncn_w, vs_ncn_l),
        "vs_chinese": wr(vs_cn_w, vs_cn_l),
        "domestic": None,
        "by_year": by_year,
        "by_opponent": opp_list[:30],
        "ranking_timeline": ranking_timeline,
        "matches": matches,
    }


def main():
    """Generate match data for top players."""
    PLAYERS_DIR.mkdir(parents=True, exist_ok=True)
    random.seed(42)

    # Load player index
    with open(OUTPUT_DIR / "index.json") as f:
        index = json.load(f)

    player_map = {p["id"]: p for p in index}

    # Get top 50 players by current rank
    top_players = [p for p in index if p.get("current_rank") and p["current_rank"] <= 50]
    top_players.sort(key=lambda p: p["current_rank"] or 999)

    # Also include historical players
    historical = [p for p in index if not p.get("current_rank") and p.get("highest_rank")]
    top_players.extend(historical)

    # All players that can be opponents
    all_opponents = [p for p in index if p.get("current_rank") and p["current_rank"] <= 200]

    for player in top_players[:50]:
        # Filter self from opponents
        opponents = [o for o in all_opponents if o["id"] != player["id"]]
        if not opponents:
            continue

        start_year = 2020
        if player.get("highest_rank") and player["highest_rank"] <= 10:
            start_year = 2015

        matches = generate_player_matches(
            player["id"], player["name"], player.get("country", "UNK"),
            opponents, start_year=start_year,
        )

        stats = compute_stats(player["id"], player.get("country", "UNK"), matches, player_map)

        filepath = PLAYERS_DIR / ("%s.json" % player["id"])
        with open(filepath, "w") as f:
            json.dump(stats, f, indent=2)

        print("  %s: %dW-%dL (%.1f%%) - %d matches" % (
            player["name"], stats["overall"]["wins"], stats["overall"]["losses"],
            stats["overall"]["rate"] * 100, len(matches),
        ))

    print("\nGenerated match data for %d players" % min(50, len(top_players)))


if __name__ == "__main__":
    main()
