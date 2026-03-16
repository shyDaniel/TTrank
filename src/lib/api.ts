import type { PlayerIndex, PlayerStats, RankingEntry, Meta } from './types';

const BASE = import.meta.env.BASE_URL + 'data';

async function fetchJson<T>(path: string): Promise<T> {
  const resp = await fetch(`${BASE}/${path}`);
  if (!resp.ok) throw new Error(`Failed to fetch ${path}: ${resp.status}`);
  return resp.json();
}

export function fetchPlayerIndex(): Promise<PlayerIndex[]> {
  return fetchJson<PlayerIndex[]>('index.json');
}

export function fetchPlayerStats(playerId: string): Promise<PlayerStats> {
  return fetchJson<PlayerStats>(`players/${playerId}.json`);
}

export function fetchRankings(year: string): Promise<RankingEntry[]> {
  return fetchJson<RankingEntry[]>(`rankings/rankings_${year}.json`);
}

export function fetchMeta(): Promise<Meta> {
  return fetchJson<Meta>('meta.json');
}
