# Final Goal

## Objective
A lightweight, statically-deployed web app serving as the Single Source of Truth for professional Men's Singles table tennis. Visualizes ITTF world rankings since 2000, international match win rates, win rates vs non-Chinese players, and for Chinese players includes domestic (CTTSL) stats. Career match details for all top players.

## Done Looks Like
- [x] Python data pipeline scrapes ITTF rankings (2001–present), match results, and player profiles
- [x] Pipeline computes win rates: overall, vs non-Chinese, domestic (Chinese players)
- [x] Frontend shows interactive ranking bump chart (top 20 over time)
- [x] Searchable player index with fuzzy search (English + Chinese names)
- [x] Player profile pages with career stats, ranking timeline, win rate charts
- [x] Filterable match history table per player (date, event, opponent, score)
- [x] Head-to-head opponent records
- [x] Historical rankings table with month/year navigation
- [ ] Chinese players have domestic stats tab (CTTSL) — deferred pending data source
- [x] Deployed to GitHub Pages with automated weekly data refresh
- [x] Responsive design (mobile-friendly via Tailwind)

## Enrichments Added
- Bump chart visualization for ranking timelines (not available on any existing TT site)
- Win rate breakdowns vs Chinese/non-Chinese opponents (unique analytical angle)
- Chinese Dominance Index chart on dashboard
- Client-side fuzzy search with Chinese name support
- Head-to-head detailed records between players

## Assumptions
- Men's Singles only for MVP; Women's added later
- Monthly ranking granularity sufficient (vs weekly)
- Static JSON data served from GitHub Pages (no backend)
- Data freshness: weekly scrape via GitHub Actions

## Out of Scope
- Women's Singles (deferred)
- Doubles/Mixed rankings
- Live match scores
- User accounts or saved preferences
- Mobile native app
