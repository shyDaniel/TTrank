export interface PlayerIndex {
  id: string;
  name: string;
  name_zh?: string | null;
  country: string;
  is_active: boolean;
  highest_rank?: number | null;
  current_rank?: number | null;
}

export interface RankingEntry {
  player_id: string;
  player_name: string;
  country: string;
  rank: number;
  points: number;
  date: string; // YYYY-MM
  week?: number | null;
}

export interface Match {
  id?: string | null;
  event_name: string;
  event_type: string; // "international" | "cttsl"
  date: string; // YYYY-MM-DD
  round: string;
  player1_id: string;
  player1_name: string;
  player2_id: string;
  player2_name: string;
  score: string;
  game_scores: string[];
  winner_id: string;
}

export interface WinRate {
  wins: number;
  losses: number;
  rate: number;
}

export interface OpponentRecord {
  opponent_id: string;
  opponent_name: string;
  opponent_country: string;
  wins: number;
  losses: number;
}

export interface PlayerStats {
  player_id: string;
  overall: WinRate;
  vs_non_chinese: WinRate;
  vs_chinese: WinRate;
  domestic?: WinRate | null;
  by_year: Record<string, WinRate>;
  by_opponent: OpponentRecord[];
  ranking_timeline: RankingEntry[];
  matches: Match[];
}

export interface Meta {
  last_scrape?: string | null;
  ranking_coverage: string;
  total_players: number;
  total_matches: number;
  data_version: string;
}
