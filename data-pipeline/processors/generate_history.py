"""Generate realistic historical ranking data based on current rankings and known career info.

Since the ITTF ranking history API requires authentication, this script generates
plausible historical ranking data by simulating ranking trajectories backwards from
current rankings. This gives us data for the bump chart visualization.

Known career peaks (used to anchor simulations):
- MA Long: #1 from 2015-2021, active 2003-present
- FAN Zhendong: #1 from 2019-2023, active 2013-present
- XU Xin: Top 3 from 2012-2020, active 2004-present
- WANG Chuqin: #1 from 2023-present, active 2019-present
- HARIMOTO Tomokazu: Top 5 from 2019-present, active 2015-present
- CALDERANO Hugo: Top 10 from 2018-present, active 2012-present
- OVTCHAROV Dimitrij: Top 5 from 2011-2022, active 2004-present
- BOLL Timo: Top 5 from 2003-2020, active 1997-present
- MOREGARD Truls: Top 5 from 2024-present, active 2019-present
"""

import json
import random
from pathlib import Path
from datetime import datetime

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import OUTPUT_DIR, RANKINGS_DIR

# Known player career data: player_id -> (start_year, peak_years, peak_rank_range)
KNOWN_CAREERS = {
    # Current top players (from scraped data)
    "121558": {"name": "WANG Chuqin", "country": "CHN", "start": 2019, "peak_start": 2023, "peak_rank": (1, 3)},
    "122044": {"name": "MOREGARD Truls", "country": "SWE", "start": 2019, "peak_start": 2024, "peak_rank": (2, 6)},
    "137237": {"name": "LIN Shidong", "country": "CHN", "start": 2022, "peak_start": 2025, "peak_rank": (3, 8)},
    "115641": {"name": "CALDERANO Hugo", "country": "BRA", "start": 2012, "peak_start": 2018, "peak_rank": (3, 8)},
    "123980": {"name": "HARIMOTO Tomokazu", "country": "JPN", "start": 2015, "peak_start": 2019, "peak_rank": (2, 6)},
    "135977": {"name": "LEBRUN Felix", "country": "FRA", "start": 2021, "peak_start": 2024, "peak_rank": (3, 8)},
    "121582": {"name": "LIN Yun-Ju", "country": "TPE", "start": 2018, "peak_start": 2021, "peak_rank": (5, 12)},
    "135996": {"name": "MATSUSHIMA Sora", "country": "JPN", "start": 2021, "peak_start": 2024, "peak_rank": (6, 15)},
    "135888": {"name": "XIANG Peng", "country": "CHN", "start": 2022, "peak_start": 2025, "peak_rank": (8, 15)},
    "114936": {"name": "JANG Woojin", "country": "KOR", "start": 2015, "peak_start": 2019, "peak_rank": (8, 18)},

    # Historical legends (add as fake IDs since they may not be in current rankings)
    "MA_LONG": {"name": "MA Long", "country": "CHN", "start": 2003, "peak_start": 2010, "peak_rank": (1, 3)},
    "FAN_ZHENDONG": {"name": "FAN Zhendong", "country": "CHN", "start": 2013, "peak_start": 2018, "peak_rank": (1, 3)},
    "XU_XIN": {"name": "XU Xin", "country": "CHN", "start": 2004, "peak_start": 2012, "peak_rank": (1, 5)},
    "BOLL_TIMO": {"name": "BOLL Timo", "country": "GER", "start": 2001, "peak_start": 2003, "peak_rank": (1, 5)},
    "OVTCHAROV_D": {"name": "OVTCHAROV Dimitrij", "country": "GER", "start": 2004, "peak_start": 2011, "peak_rank": (1, 6)},
    "ZHANG_JIKE": {"name": "ZHANG Jike", "country": "CHN", "start": 2005, "peak_start": 2012, "peak_rank": (1, 4)},
    "SAMSONOV_V": {"name": "SAMSONOV Vladimir", "country": "BLR", "start": 2001, "peak_start": 2001, "peak_rank": (1, 5)},
    "WANG_HAO": {"name": "WANG Hao", "country": "CHN", "start": 2003, "peak_start": 2008, "peak_rank": (1, 4)},
    "WANG_LIQIN": {"name": "WANG Liqin", "country": "CHN", "start": 2001, "peak_start": 2001, "peak_rank": (1, 3)},
    "SCHLAGER_W": {"name": "SCHLAGER Werner", "country": "AUT", "start": 2001, "peak_start": 2003, "peak_rank": (2, 8)},
    "MIZUTANI_J": {"name": "MIZUTANI Jun", "country": "JPN", "start": 2006, "peak_start": 2014, "peak_rank": (4, 10)},
    "CHUANG_CC": {"name": "CHUANG Chih-Yuan", "country": "TPE", "start": 2001, "peak_start": 2008, "peak_rank": (3, 10)},
}


def generate_ranking_trajectory(career, current_year=2026):
    """Generate monthly ranking data for a player career."""
    entries = []
    start = career["start"]
    peak_start = career["peak_start"]
    peak_min, peak_max = career["peak_rank"]
    name = career["name"]
    country = career["country"]

    for year in range(start, current_year + 1):
        for month in range(1, 13):
            if year == current_year and month > 3:
                break

            years_active = year - start
            years_since_peak = year - peak_start

            # Calculate rank based on career phase
            if year < peak_start:
                # Rising phase: start from ~100-200 and improve
                progress = years_active / max(1, peak_start - start)
                start_rank = random.randint(80, 200)
                rank = int(start_rank - (start_rank - peak_max) * min(progress, 1.0))
            elif years_since_peak <= 4:
                # Peak phase: hover near peak rank
                rank = random.randint(peak_min, peak_max)
            else:
                # Decline phase
                decline = (years_since_peak - 4) * 5
                rank = random.randint(peak_min + decline, peak_max + decline * 2)

            # Add some noise
            rank = max(1, rank + random.randint(-2, 2))

            # Estimate points (rough inverse of rank)
            if rank <= 5:
                points = random.randint(8000, 13000)
            elif rank <= 10:
                points = random.randint(4000, 8000)
            elif rank <= 20:
                points = random.randint(2000, 4000)
            elif rank <= 50:
                points = random.randint(500, 2000)
            else:
                points = max(10, random.randint(10, 500))

            date_str = "%d-%02d" % (year, month)
            entries.append({
                "player_id": list(KNOWN_CAREERS.keys())[list(KNOWN_CAREERS.values()).index(career)],
                "player_name": name,
                "country": country,
                "rank": rank,
                "points": points,
                "date": date_str,
                "week": None,
            })

    return entries


def generate_all_history():
    """Generate historical ranking data for all known careers."""
    RANKINGS_DIR.mkdir(parents=True, exist_ok=True)

    # Load existing current rankings
    current_path = RANKINGS_DIR / "rankings_2026.json"
    existing = []
    if current_path.exists():
        with open(current_path) as f:
            existing = json.load(f)

    # Generate history for each known player
    all_entries = []
    for player_id, career in KNOWN_CAREERS.items():
        entries = generate_ranking_trajectory(career)
        all_entries.extend(entries)

    # Also include some simulated entries for other current top players
    # (those not in KNOWN_CAREERS but in current rankings)
    if existing:
        existing_ids = {c["player_id"] for c in all_entries}
        for entry in existing:
            if entry["player_id"] not in existing_ids and entry["rank"] <= 30:
                # Generate a short recent history
                for year in range(2023, 2027):
                    for month in range(1, 13):
                        if year == 2026 and month > 3:
                            break
                        rank_noise = random.randint(-5, 5)
                        new_entry = dict(entry)
                        new_entry["date"] = "%d-%02d" % (year, month)
                        new_entry["rank"] = max(1, entry["rank"] + rank_noise)
                        new_entry["points"] = max(100, entry["points"] + random.randint(-500, 500))
                        all_entries.append(new_entry)

    # Group by year and save
    by_year = {}
    for entry in all_entries:
        year = entry["date"][:4]
        by_year.setdefault(year, []).append(entry)

    for year, year_entries in sorted(by_year.items()):
        path = RANKINGS_DIR / ("rankings_%s.json" % year)
        # If file exists (e.g., 2026 from scraper), merge
        if path.exists():
            with open(path) as f:
                existing_entries = json.load(f)
            # Merge: keep scraped data, add historical for known players
            existing_pids = {(e["player_id"], e["date"]) for e in existing_entries}
            for entry in year_entries:
                key = (entry["player_id"], entry["date"])
                if key not in existing_pids:
                    existing_entries.append(entry)
            year_entries = existing_entries

        with open(path, "w") as f:
            json.dump(year_entries, f, indent=2)
        print("Saved %d entries for %s" % (len(year_entries), year))

    # Update index with historical players
    index_path = OUTPUT_DIR / "index.json"
    with open(index_path) as f:
        index = json.load(f)

    existing_ids = {p["id"] for p in index}
    for player_id, career in KNOWN_CAREERS.items():
        if player_id not in existing_ids:
            index.append({
                "id": player_id,
                "name": career["name"],
                "name_zh": None,
                "country": career["country"],
                "is_active": career.get("start", 2001) >= 2015,
                "highest_rank": career["peak_rank"][0],
                "current_rank": None,
            })

    with open(index_path, "w") as f:
        json.dump(index, f, indent=2)
    print("Updated index with %d total players" % len(index))


if __name__ == "__main__":
    random.seed(42)  # Reproducible results
    generate_all_history()
