"""Scrape ITTF Men's Singles rankings from results.ittf.link.

The rankings page uses Joomla/Fabrik (List ID 57).
URL: /index.php/ittf-rankings/ittf-ranking-men-singles/list/57
Paginated via limitstart57 parameter, 50 per page.
Total: ~1215 players.

Table structure (10 columns):
  0: # (row number)
  1: Ranking Position
  2: Difference (change link)
  3: Points
  4: Name (with profile link containing player_id_raw)
  5: Flag (image)
  6: Association (full name like "CHINA")
  7: Continent
  8: Ranking progress (link)
  9: (empty)
"""

import asyncio
import json
import re
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Dict

import httpx
from bs4 import BeautifulSoup

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    ITTF_BASE_URL,
    RATE_LIMIT_SECONDS,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    USER_AGENT,
    OUTPUT_DIR,
    RANKINGS_DIR,
    PLAYERS_DIR,
)
from models.schema import Player, RankingEntry

# Association full name to ISO 3-letter code mapping
ASSOCIATION_TO_CODE = {
    "CHINA": "CHN", "JAPAN": "JPN", "KOREA REPUBLIC": "KOR", "CHINESE TAIPEI": "TPE",
    "HONG KONG, CHINA": "HKG", "INDIA": "IND", "SINGAPORE": "SGP", "THAILAND": "THA",
    "IRAN": "IRI", "QATAR": "QAT", "SAUDI ARABIA": "KSA", "UZBEKISTAN": "UZB",
    "KAZAKHSTAN": "KAZ", "LEBANON": "LBN", "INDONESIA": "INA", "MALAYSIA": "MAS",
    "PAKISTAN": "PAK", "VIETNAM": "VIE", "PHILIPPINES": "PHI", "MONGOLIA": "MGL",
    "GERMANY": "GER", "SWEDEN": "SWE", "FRANCE": "FRA", "DENMARK": "DEN",
    "SLOVENIA": "SLO", "AUSTRIA": "AUT", "CROATIA": "CRO", "PORTUGAL": "POR",
    "ENGLAND": "ENG", "BELGIUM": "BEL", "ROMANIA": "ROU", "POLAND": "POL",
    "CZECH REPUBLIC": "CZE", "SPAIN": "ESP", "SLOVAKIA": "SVK", "HUNGARY": "HUN",
    "NETHERLANDS": "NED", "GREECE": "GRE", "ITALY": "ITA", "LUXEMBOURG": "LUX",
    "FINLAND": "FIN", "NORWAY": "NOR", "SWITZERLAND": "SUI", "TURKEY": "TUR",
    "UKRAINE": "UKR", "RUSSIA": "RUS", "SERBIA": "SRB", "BELARUS": "BLR",
    "BRAZIL": "BRA", "ARGENTINA": "ARG", "CHILE": "CHI", "CUBA": "CUB",
    "PUERTO RICO": "PUR", "CANADA": "CAN", "COLOMBIA": "COL", "MEXICO": "MEX",
    "UNITED STATES": "USA", "AUSTRALIA": "AUS", "NEW ZEALAND": "NZL",
    "NIGERIA": "NGR", "EGYPT": "EGY", "SOUTH AFRICA": "RSA", "TUNISIA": "TUN",
    "ALGERIA": "ALG", "CAMEROON": "CMR", "DEMOCRATIC REPUBLIC OF THE CONGO": "COD",
    "INDIVIDUAL NEUTRAL ATHLETES": "AIN",
}


def normalize_country(association: str) -> str:
    """Convert full association name to 3-letter ISO code."""
    assoc_upper = association.strip().upper()
    if assoc_upper in ASSOCIATION_TO_CODE:
        return ASSOCIATION_TO_CODE[assoc_upper]
    if len(assoc_upper) == 3 and assoc_upper.isalpha():
        return assoc_upper
    for full_name, code in ASSOCIATION_TO_CODE.items():
        if full_name in assoc_upper or assoc_upper in full_name:
            return code
    return assoc_upper[:3] if assoc_upper else "UNK"


def parse_rankings_page(html: str, date: str) -> Tuple[List[RankingEntry], List[Player], int]:
    """Parse a rankings HTML page. Returns (entries, players, total_count)."""
    soup = BeautifulSoup(html, "lxml")
    entries = []
    players = []
    total = 0

    table = soup.find("table", class_=re.compile(r"table"))
    if not table:
        return entries, players, total

    # Extract total from "Total: 1215" text in pagination row
    total_match = re.search(r"Total:\s*(\d[\d,]*)", table.get_text())
    if total_match:
        total = int(total_match.group(1).replace(",", ""))

    rows = table.find_all("tr")
    for row in rows:
        cells = row.find_all("td")
        if len(cells) < 7:
            continue

        # Column 1: rank position
        rank_text = cells[1].get_text(strip=True)
        if not rank_text.isdigit():
            continue
        rank = int(rank_text)

        # Column 3: points
        points_text = cells[3].get_text(strip=True).replace(",", "")
        points = int(points_text) if points_text.isdigit() else 0

        # Column 4: name with profile link
        name_link = cells[4].find("a")
        player_name = cells[4].get_text(strip=True)
        player_id = ""
        if name_link:
            player_name = name_link.get_text(strip=True)
            href = name_link.get("href", "")
            id_match = re.search(r"player_id_raw=(\d+)", href)
            if id_match:
                player_id = id_match.group(1)

        # Column 6: association name
        association = cells[6].get_text(strip=True)
        country = normalize_country(association)

        if player_name and rank > 0:
            entries.append(RankingEntry(
                player_id=player_id or "unk_%d" % rank,
                player_name=player_name,
                country=country,
                rank=rank,
                points=points,
                date=date,
            ))
            players.append(Player(
                id=player_id or "unk_%d" % rank,
                name=player_name,
                country=country,
                current_rank=rank,
                current_points=points,
            ))

    return entries, players, total


async def scrape_all_rankings(client: httpx.AsyncClient) -> Tuple[List[RankingEntry], List[Player]]:
    """Scrape all pages of current Men's Singles rankings."""
    all_entries = []  # type: List[RankingEntry]
    all_players = []  # type: List[Player]
    current_date = datetime.now().strftime("%Y-%m")

    base_url = "%s/index.php/ittf-rankings/ittf-ranking-men-singles/list/57" % ITTF_BASE_URL

    # Page 1
    print("Fetching rankings page 1...")
    resp = await client.get(base_url, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()

    entries, players, total = parse_rankings_page(resp.text, current_date)
    all_entries.extend(entries)
    all_players.extend(players)

    if total == 0:
        total = 1215
    total_pages = (total + 50 - 1) // 50
    print("Total: %d players, %d pages. Got %d from page 1." % (total, total_pages, len(entries)))

    # Remaining pages
    for page in range(1, total_pages):
        offset = page * 50
        url = "%s?resetfilters=0&clearordering=0&clearfilters=0&limitstart57=%d" % (base_url, offset)
        print("Page %d/%d (offset=%d)..." % (page + 1, total_pages, offset))

        await asyncio.sleep(RATE_LIMIT_SECONDS)
        for attempt in range(MAX_RETRIES):
            try:
                resp = await client.get(url, timeout=REQUEST_TIMEOUT)
                resp.raise_for_status()
                entries, players, _ = parse_rankings_page(resp.text, current_date)
                all_entries.extend(entries)
                all_players.extend(players)
                print("  Got %d entries" % len(entries))
                break
            except Exception as e:
                print("  Retry %d: %s" % (attempt + 1, e))
                await asyncio.sleep(RATE_LIMIT_SECONDS * (attempt + 2))

    print("\nTotal scraped: %d entries, %d players" % (len(all_entries), len(all_players)))
    return all_entries, all_players


def save_data(entries, players):
    """Save scraped data to JSON files."""
    RANKINGS_DIR.mkdir(parents=True, exist_ok=True)
    PLAYERS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Save current rankings grouped by year
    by_year = {}  # type: Dict[str, list]
    for entry in entries:
        year = entry.date[:4]
        by_year.setdefault(year, []).append(entry.model_dump())

    for year, year_entries in by_year.items():
        path = RANKINGS_DIR / ("rankings_%s.json" % year)
        with open(path, "w") as f:
            json.dump(year_entries, f, indent=2)
        print("Saved %d entries to %s" % (len(year_entries), path.name))

    # Save deduplicated player index
    seen = set()
    index = []
    for p in players:
        if p.id not in seen:
            seen.add(p.id)
            index.append({
                "id": p.id,
                "name": p.name,
                "name_zh": p.name_zh,
                "country": p.country,
                "is_active": p.is_active,
                "highest_rank": p.highest_rank or p.current_rank,
                "current_rank": p.current_rank,
            })

    with open(OUTPUT_DIR / "index.json", "w") as f:
        json.dump(index, f, indent=2)
    print("Saved %d players to index.json" % len(index))

    return index


async def main():
    """Run the rankings scraper."""
    headers = {"User-Agent": USER_AGENT}
    async with httpx.AsyncClient(headers=headers, follow_redirects=True) as client:
        entries, players = await scrape_all_rankings(client)
        save_data(entries, players)


if __name__ == "__main__":
    asyncio.run(main())
