# Architecture

## Purpose
Single Source of Truth web app for professional table tennis Men's Singles rankings, match results, and analytics since 2000.

## Stack & Why
- **Python 3.9+ (data pipeline)** — httpx + BeautifulSoup for scraping ITTF results portal; Pydantic for data validation; outputs static JSON
- **Vite + React 19 + TypeScript (frontend)** — lightweight, fast dev/build, no SSR needed for a data dashboard
- **Observable Plot** — ranking bump charts; ~90KB vs Vega-Lite's 300KB+
- **Recharts** — simpler bar/line charts for win rates
- **TanStack Table** — sortable/filterable match history
- **TanStack React Query** — data fetching with caching
- **Fuse.js** — client-side fuzzy search over player index
- **Tailwind CSS v4** — utility-first styling
- **GitHub Pages** — free static hosting, auto-deploy via Actions

## Key Modules
- `data-pipeline/scrapers/` — Individual scrapers per data source (ITTF rankings, matches, players, CTTSL)
- `data-pipeline/processors/` — Compute win rates, build search index, generate timeseries
- `data-pipeline/models/` — Pydantic schemas defining the data contract
- `src/pages/` — Dashboard, Rankings, PlayerProfile, Search
- `src/components/charts/` — BumpChart, RankingTimeline, WinRateBar, WinRateByYear
- `src/components/tables/` — MatchHistoryTable, RankingTable
- `src/hooks/` — Data fetching hooks (usePlayerData, useRankingData, usePlayerIndex)

## Non-Obvious Decisions
- **Static JSON over SQLite** — Total data ~50-80MB. Splitting by year/player allows lazy loading. No server needed. If data grows past 100MB, migrate to SQLite build step.
- **Observable Plot over Vega-Lite** — 1/3 bundle size, first-class bump chart support, cleaner React integration via refs.
- **No backend** — "Real-time feel" from weekly GitHub Actions cron that scrapes, commits JSON, triggers redeploy. Users always see fresh data.
- **ITTF player IDs as primary keys** — Stable numeric IDs from results.ittf.link URLs. Avoids name-matching ambiguity across sources.
- **Scrape over paid API** — Sportradar/DataSportsGroup exist but cost money. ITTF results portal is free and has data since 2001.
