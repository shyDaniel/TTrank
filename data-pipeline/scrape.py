#!/usr/bin/env python3
"""Main orchestrator for the ITTF data pipeline.

Usage:
    python scrape.py              # Run full pipeline
    python scrape.py rankings     # Scrape rankings only
    python scrape.py matches      # Scrape matches only
    python scrape.py process      # Process win rates only
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config import OUTPUT_DIR, META_FILE
from models.schema import Meta


async def run_rankings():
    """Scrape current rankings and ranking history."""
    from scrapers.ittf_rankings import main as rankings_main
    await rankings_main()


async def run_matches():
    """Scrape match results for top players."""
    from scrapers.ittf_matches import main as matches_main
    await matches_main()


def run_process():
    """Compute win rates from scraped data."""
    from processors.compute_winrates import process_all_players
    process_all_players()


def save_meta():
    """Save pipeline metadata."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Count data
    index_path = OUTPUT_DIR / "index.json"
    total_players = 0
    if index_path.exists():
        with open(index_path) as f:
            total_players = len(json.load(f))

    players_dir = OUTPUT_DIR / "players"
    total_matches = 0
    if players_dir.exists():
        for filepath in players_dir.glob("*.json"):
            with open(filepath) as f:
                data = json.load(f)
                total_matches += len(data.get("matches", []))

    meta = Meta(
        last_scrape=datetime.now().isoformat(),
        total_players=total_players,
        total_matches=total_matches,
        data_version="1.0",
    )

    with open(META_FILE, "w") as f:
        json.dump(meta.model_dump(), f, indent=2)
    print(f"Meta saved: {total_players} players, {total_matches} matches")


async def main():
    """Run the full pipeline."""
    command = sys.argv[1] if len(sys.argv) > 1 else "all"

    if command in ("all", "rankings"):
        print("=" * 60)
        print("STEP 1: Scraping rankings...")
        print("=" * 60)
        await run_rankings()

    if command in ("all", "matches"):
        print("=" * 60)
        print("STEP 2: Scraping matches...")
        print("=" * 60)
        await run_matches()

    if command in ("all", "process"):
        print("=" * 60)
        print("STEP 3: Computing win rates...")
        print("=" * 60)
        run_process()

    print("=" * 60)
    print("Saving metadata...")
    print("=" * 60)
    save_meta()
    print("Pipeline complete!")


if __name__ == "__main__":
    asyncio.run(main())
