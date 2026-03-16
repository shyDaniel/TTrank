"""Scrape match results from results.ittf.link.

Match data is available through:
1. Players Matches per Event: /index.php/matches/players-matches-per-event
2. Win Rate pages: /index.php/statistics/win-rate-all-events
3. Head to Head: /index.php/head-to-head

The pages use Fabrik components with AJAX loading.
Since these pages are JS-heavy, we use the Fabrik AJAX endpoint directly.
"""

import asyncio
import json
import re
import time
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    ITTF_BASE_URL,
    ITTF_MATCHES,
    ITTF_WIN_RATE,
    RATE_LIMIT_SECONDS,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    USER_AGENT,
    PLAYERS_DIR,
)
from models.schema import Match, PlayerStats, WinRate, OpponentRecord


def parse_matches_page(html: str, player_id: str, player_name: str) -> list[Match]:
    """Parse match results from an HTML page."""
    soup = BeautifulSoup(html, "lxml")
    matches: list[Match] = []

    # Find tables with match data
    tables = soup.find_all("table")
    for table in tables:
        rows = table.find_all("tr")
        for row in rows:
            cells = row.find_all("td")
            if len(cells) < 4:
                continue

            texts = [c.get_text(strip=True) for c in cells]

            # Look for score patterns like "4-1", "3-2", "4-0"
            score_pattern = re.compile(r"^(\d)-(\d)$")
            score = ""
            score_idx = -1
            for i, text in enumerate(texts):
                if score_pattern.match(text):
                    score = text
                    score_idx = i
                    break

            if not score:
                continue

            # Try to extract event, date, opponent, round
            event_name = ""
            date = ""
            opponent_name = ""
            round_name = ""

            # Look for date pattern YYYY-MM-DD or DD/MM/YYYY
            for text in texts:
                date_match = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
                if date_match:
                    date = date_match.group(0)
                    break
                date_match = re.search(r"(\d{2})/(\d{2})/(\d{4})", text)
                if date_match:
                    date = f"{date_match.group(3)}-{date_match.group(2)}-{date_match.group(1)}"
                    break

            # Look for round abbreviations
            round_patterns = {"F", "SF", "QF", "R16", "R32", "R64", "RR", "Group", "Final", "Semi"}
            for text in texts:
                for rp in round_patterns:
                    if rp.lower() in text.lower():
                        round_name = rp
                        break

            # Find opponent (linked name that's not the current player)
            for cell in cells:
                links = cell.find_all("a")
                for link in links:
                    name = link.get_text(strip=True)
                    if name and name != player_name and len(name) > 2:
                        opponent_name = name
                        break
                if opponent_name:
                    break

            # If no linked opponent, look for name-like text
            if not opponent_name:
                for text in texts:
                    if re.match(r"^[A-Z][a-z]+ [A-Z][a-z]+", text) or re.match(r"^[A-Z]{2,}", text):
                        if text != player_name:
                            opponent_name = text
                            break

            if opponent_name and score:
                # Determine winner
                g1, g2 = map(int, score.split("-"))
                winner_id = player_id if g1 > g2 else "opponent"

                match = Match(
                    event_name=event_name or "Unknown Event",
                    date=date or "2000-01-01",
                    round=round_name,
                    player1_id=player_id,
                    player1_name=player_name,
                    player2_id="",  # Will be resolved later
                    player2_name=opponent_name,
                    score=score,
                    winner_id=winner_id,
                )
                matches.append(match)

    return matches


def parse_win_rate_page(html: str) -> dict:
    """Parse win rate statistics from HTML."""
    soup = BeautifulSoup(html, "lxml")
    stats = {}

    # Look for win/loss numbers
    for text_node in soup.find_all(string=re.compile(r"\d+\s*[-/]\s*\d+")):
        text = text_node.strip()
        match = re.search(r"(\d+)\s*[-/]\s*(\d+)", text)
        if match:
            wins = int(match.group(1))
            losses = int(match.group(2))
            total = wins + losses
            if total > 0:
                stats["wins"] = wins
                stats["losses"] = losses
                stats["rate"] = wins / total

    return stats


async def scrape_player_matches(
    client: httpx.AsyncClient, player_name: str, player_id: str
) -> list[Match]:
    """Scrape all match results for a specific player."""
    url = f"{ITTF_BASE_URL}{ITTF_MATCHES}"
    all_matches: list[Match] = []

    # Submit filter with player name
    params = {
        "fabrik___filter[list_14_com_fabrik_14][value][0]": player_name,
        "fabrik___filter[list_14_com_fabrik_14][condition][0]": "=",
        "fabrik___filter[list_14_com_fabrik_14][join][0]": "AND",
        "fabrik___filter[list_14_com_fabrik_14][search_type][0]": "normal",
        "limit14": "0",  # Try to get all results
        "limitstart14": "0",
    }

    print(f"  Fetching matches for {player_name}")

    for attempt in range(MAX_RETRIES):
        try:
            resp = await client.get(url, params=params, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            matches = parse_matches_page(resp.text, player_id, player_name)
            all_matches.extend(matches)
            break
        except (httpx.HTTPError, httpx.TimeoutException) as e:
            print(f"  Retry {attempt + 1}/{MAX_RETRIES}: {e}")
            await asyncio.sleep(RATE_LIMIT_SECONDS * (attempt + 1))

    # Paginate if needed
    page = 1
    while len(all_matches) >= page * 50:  # If we got a full page, try next
        offset = page * 50
        params["limitstart14"] = str(offset)
        await asyncio.sleep(RATE_LIMIT_SECONDS)

        for attempt in range(MAX_RETRIES):
            try:
                resp = await client.get(url, params=params, timeout=REQUEST_TIMEOUT)
                resp.raise_for_status()
                matches = parse_matches_page(resp.text, player_id, player_name)
                if not matches:
                    break
                all_matches.extend(matches)
                break
            except (httpx.HTTPError, httpx.TimeoutException) as e:
                await asyncio.sleep(RATE_LIMIT_SECONDS * (attempt + 1))

        page += 1
        if page > 100:  # Safety limit
            break

    print(f"  Found {len(all_matches)} matches for {player_name}")
    return all_matches


def save_player_data(player_id: str, stats: PlayerStats):
    """Save player statistics and match data."""
    PLAYERS_DIR.mkdir(parents=True, exist_ok=True)
    filepath = PLAYERS_DIR / f"{player_id}.json"
    with open(filepath, "w") as f:
        json.dump(stats.model_dump(), f, indent=2)


async def main():
    """Run the match scraper for top players."""
    import json as json_mod

    # Load player index
    index_path = Path(__file__).parent.parent.parent / "public" / "data" / "index.json"
    if not index_path.exists():
        print("Run ittf_rankings.py first to generate player index")
        return

    with open(index_path) as f:
        players = json_mod.load(f)

    # Scrape top 50 players
    top_players = [p for p in players if p.get("current_rank") and p["current_rank"] <= 50]

    headers = {"User-Agent": USER_AGENT}
    async with httpx.AsyncClient(headers=headers, follow_redirects=True) as client:
        for player in top_players:
            await asyncio.sleep(RATE_LIMIT_SECONDS)
            matches = await scrape_player_matches(
                client, player["name"], player["id"]
            )

            stats = PlayerStats(
                player_id=player["id"],
                matches=matches,
            )
            save_player_data(player["id"], stats)


if __name__ == "__main__":
    asyncio.run(main())
