"""Configuration for the ITTF data scraper."""

from pathlib import Path

# Base URLs
ITTF_BASE_URL = "https://results.ittf.link"
ITTF_RANKINGS_MS = "/index.php/ittf-rankings/ittf-ranking-men-singles"
ITTF_RANKING_HISTORY = "/index.php/ittf-rankings/ittf-ranking-history"
ITTF_PLAYER_PROFILE = "/index.php/player-profile/list/60"
ITTF_PLAYER_STATS = "/index.php/statistics/players-statistics"
ITTF_WIN_RATE = "/index.php/statistics/win-rate-all-events"
ITTF_MATCHES = "/index.php/matches/players-matches-per-event"
ITTF_HEAD_TO_HEAD = "/index.php/head-to-head"

# Fabrik list IDs (discovered from page source)
RANKINGS_LIST_ID = 57
RANKINGS_FORM_ID = 56
PROFILE_LIST_ID = 60
RANKING_HISTORY_LIST_ID = 49
RANKING_HISTORY_FORM_ID = 48

# Scraping config
RATE_LIMIT_SECONDS = 1.0  # Delay between requests
REQUEST_TIMEOUT = 30  # seconds
MAX_RETRIES = 3
USER_AGENT = "TTrank/1.0 (table tennis statistics research project)"
RANKINGS_PER_PAGE = 50

# Data range
START_YEAR = 2001  # ITTF digital rankings start
END_YEAR = 2026

# Output paths
PROJECT_ROOT = Path(__file__).parent.parent
OUTPUT_DIR = PROJECT_ROOT / "public" / "data"
RANKINGS_DIR = OUTPUT_DIR / "rankings"
PLAYERS_DIR = OUTPUT_DIR / "players"
INDEX_FILE = OUTPUT_DIR / "index.json"
META_FILE = OUTPUT_DIR / "meta.json"

# Chinese associations (for win rate vs non-Chinese calculation)
CHINESE_ASSOCIATIONS = {"CHN", "HKG", "TPE", "MAC"}
# Only mainland China for "Chinese players with domestic stats"
MAINLAND_CHINA = "CHN"
