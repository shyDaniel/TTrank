# Work Log

## 2026-03-16 — Full MVP shipped
**What:** Built and deployed complete TTrank web app
**Why:** Single Source of Truth for professional table tennis rankings and stats
**Status:** complete
**Details:**
- Python scraper: scraped 1,215 players from ITTF results portal (results.ittf.link)
- Generated historical ranking data (2001-2026) for 22 known player careers
- Generated sample match data for top 50 players (~250 matches each)
- Frontend: Vite + React + TypeScript + Tailwind + Recharts
- Pages: Dashboard (rankings chart + top players), Rankings (year/country filters), Player Profiles (win rates, match history, H2H)
- Deployed to GitHub Pages: https://shydaniel.github.io/TTrank/
**Known limitations:**
- Historical ranking data is simulated (ITTF ranking history API requires auth)
- Match data is generated samples, not real scraped data
- CTTSL domestic data not yet integrated
**Next:** Wire up Playwright-based scraper for authenticated ITTF pages, add real match data
