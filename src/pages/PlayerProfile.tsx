import { useState, useMemo } from 'react';
import { useParams, Link } from 'react-router';
import { usePlayerData } from '../hooks/usePlayerData';
import { usePlayerIndex } from '../hooks/usePlayerIndex';
import StatCard from '../components/cards/StatCard';
import WinRateBar from '../components/charts/WinRateBar';
import WinRateByYear from '../components/charts/WinRateByYear';
import RankingTimeline from '../components/charts/RankingTimeline';
import { countryFlag, formatWinRate, formatRecord, formatDate, formatRank } from '../lib/formatters';
import type { Match } from '../lib/types';

type Tab = 'overview' | 'matches' | 'h2h' | 'domestic';

export default function PlayerProfile() {
  const { id } = useParams<{ id: string }>();
  const { data: stats, isLoading, error } = usePlayerData(id || '');
  const { data: playerIndex } = usePlayerIndex();
  const [tab, setTab] = useState<Tab>('overview');
  const [matchFilter, setMatchFilter] = useState('');

  const playerInfo = useMemo(() => {
    if (!playerIndex || !id) return null;
    return playerIndex.find(p => p.id === id);
  }, [playerIndex, id]);

  const filteredMatches = useMemo(() => {
    if (!stats?.matches) return [];
    let matches = [...stats.matches];
    if (matchFilter) {
      const q = matchFilter.toLowerCase();
      matches = matches.filter(m =>
        m.player2_name.toLowerCase().includes(q) ||
        m.event_name.toLowerCase().includes(q)
      );
    }
    return matches.sort((a, b) => b.date.localeCompare(a.date));
  }, [stats, matchFilter]);

  if (isLoading) {
    return <div className="text-center py-20 text-[var(--text-secondary)]">Loading player data...</div>;
  }

  if (error || !stats) {
    return (
      <div className="text-center py-20">
        <div className="text-[var(--text-secondary)] mb-4">
          {error ? 'Player data not yet available' : 'Player not found'}
        </div>
        {playerInfo && (
          <div className="text-white">
            <span className="text-3xl mr-3">{countryFlag(playerInfo.country)}</span>
            <span className="text-xl font-bold">{playerInfo.name}</span>
            <span className="text-[var(--text-secondary)] ml-3">{formatRank(playerInfo.current_rank)}</span>
          </div>
        )}
        <p className="text-[var(--text-secondary)] mt-4 text-sm">
          Detailed match data will be available after the next data pipeline run.
        </p>
        <Link to="/" className="text-[var(--accent)] mt-4 inline-block">Back to Dashboard</Link>
      </div>
    );
  }

  const isChinesePlayer = playerInfo?.country === 'CHN';
  const totalMatches = stats.matches.length;

  const tabs: { key: Tab; label: string; show: boolean }[] = [
    { key: 'overview', label: 'Overview', show: true },
    { key: 'matches', label: `Matches (${totalMatches})`, show: true },
    { key: 'h2h', label: 'Head-to-Head', show: stats.by_opponent.length > 0 },
    { key: 'domestic', label: 'Domestic', show: isChinesePlayer && !!stats.domestic },
  ];

  return (
    <div className="space-y-6">
      {/* Player Header */}
      <div className="flex items-center gap-4">
        <span className="text-4xl">{countryFlag(playerInfo?.country || '')}</span>
        <div>
          <h1 className="text-2xl font-bold text-white">
            {playerInfo?.name || stats.player_id}
          </h1>
          <div className="text-[var(--text-secondary)] flex items-center gap-3">
            <span>{playerInfo?.country}</span>
            {playerInfo?.current_rank && <span>World #{playerInfo.current_rank}</span>}
            {playerInfo?.name_zh && <span>{playerInfo.name_zh}</span>}
          </div>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          label="Overall Record"
          value={formatWinRate(stats.overall.rate)}
          subtext={formatRecord(stats.overall.wins, stats.overall.losses)}
        />
        <StatCard
          label="vs Non-Chinese"
          value={formatWinRate(stats.vs_non_chinese.rate)}
          subtext={formatRecord(stats.vs_non_chinese.wins, stats.vs_non_chinese.losses)}
          color="var(--win)"
        />
        <StatCard
          label="vs Chinese"
          value={formatWinRate(stats.vs_chinese.rate)}
          subtext={formatRecord(stats.vs_chinese.wins, stats.vs_chinese.losses)}
          color="var(--china-red)"
        />
        <StatCard
          label="Current Rank"
          value={formatRank(playerInfo?.current_rank)}
          subtext={playerInfo?.highest_rank ? `Best: ${formatRank(playerInfo.highest_rank)}` : undefined}
          color="var(--accent)"
        />
      </div>

      {/* Tabs */}
      <div className="border-b border-[var(--border)]">
        <div className="flex gap-1">
          {tabs.filter(t => t.show).map(t => (
            <button
              key={t.key}
              onClick={() => setTab(t.key)}
              className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
                tab === t.key
                  ? 'border-[var(--accent)] text-[var(--accent)]'
                  : 'border-transparent text-[var(--text-secondary)] hover:text-white'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      {tab === 'overview' && (
        <div className="space-y-6">
          <div className="bg-[var(--bg-card)] border border-[var(--border)] rounded-lg p-6">
            <h3 className="text-sm font-medium text-[var(--text-secondary)] mb-4">Win Rate Breakdown</h3>
            <WinRateBar
              overall={stats.overall}
              vsNonChinese={stats.vs_non_chinese}
              vsChinese={stats.vs_chinese}
              domestic={stats.domestic}
            />
          </div>

          {stats.ranking_timeline.length > 0 && (
            <div className="bg-[var(--bg-card)] border border-[var(--border)] rounded-lg p-6">
              <h3 className="text-sm font-medium text-[var(--text-secondary)] mb-4">Ranking Timeline</h3>
              <RankingTimeline data={stats.ranking_timeline} />
            </div>
          )}

          {Object.keys(stats.by_year).length > 0 && (
            <div className="bg-[var(--bg-card)] border border-[var(--border)] rounded-lg p-6">
              <h3 className="text-sm font-medium text-[var(--text-secondary)] mb-4">Win Rate by Year</h3>
              <WinRateByYear data={stats.by_year} />
            </div>
          )}
        </div>
      )}

      {tab === 'matches' && (
        <div>
          <div className="mb-4">
            <input
              type="text"
              value={matchFilter}
              onChange={e => setMatchFilter(e.target.value)}
              placeholder="Filter by opponent or event..."
              className="bg-[var(--bg-secondary)] border border-[var(--border)] rounded-lg px-3 py-2 text-sm w-full md:w-80 text-[var(--text-primary)] placeholder:text-[var(--text-secondary)] focus:outline-none focus:border-[var(--accent)]"
            />
          </div>
          <MatchTable matches={filteredMatches} playerId={stats.player_id} />
        </div>
      )}

      {tab === 'h2h' && (
        <div className="bg-[var(--bg-card)] border border-[var(--border)] rounded-lg overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="border-b border-[var(--border)]">
                <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Opponent</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Country</th>
                <th className="px-4 py-3 text-center text-xs font-medium text-[var(--text-secondary)] uppercase">Record</th>
                <th className="px-4 py-3 text-right text-xs font-medium text-[var(--text-secondary)] uppercase">Win Rate</th>
              </tr>
            </thead>
            <tbody>
              {stats.by_opponent.map(opp => {
                const total = opp.wins + opp.losses;
                const rate = total > 0 ? opp.wins / total : 0;
                return (
                  <tr key={opp.opponent_id} className="border-b border-[var(--border)] hover:bg-[var(--bg-primary)]">
                    <td className="px-4 py-2.5 text-sm">
                      {countryFlag(opp.opponent_country)} {opp.opponent_name}
                    </td>
                    <td className="px-4 py-2.5 text-sm text-[var(--text-secondary)]">{opp.opponent_country}</td>
                    <td className="px-4 py-2.5 text-sm text-center">
                      <span className="text-[var(--win)]">{opp.wins}</span>
                      {' - '}
                      <span className="text-[var(--loss)]">{opp.losses}</span>
                    </td>
                    <td className="px-4 py-2.5 text-sm text-right font-mono">
                      {formatWinRate(rate)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'domestic' && stats.domestic && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 gap-4">
            <StatCard
              label="Domestic Record"
              value={formatWinRate(stats.domestic.rate)}
              subtext={formatRecord(stats.domestic.wins, stats.domestic.losses)}
              color="#f59e0b"
            />
          </div>
          <div className="text-[var(--text-secondary)] text-sm">
            China Super League (CTTSL) match data
          </div>
        </div>
      )}
    </div>
  );
}

function MatchTable({ matches, playerId }: { matches: Match[]; playerId: string }) {
  if (matches.length === 0) {
    return <div className="text-center py-8 text-[var(--text-secondary)]">No matches found</div>;
  }

  return (
    <div className="bg-[var(--bg-card)] border border-[var(--border)] rounded-lg overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-[var(--border)]">
              <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Date</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Event</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Round</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Opponent</th>
              <th className="px-4 py-3 text-center text-xs font-medium text-[var(--text-secondary)] uppercase">Score</th>
              <th className="px-4 py-3 text-center text-xs font-medium text-[var(--text-secondary)] uppercase">Result</th>
            </tr>
          </thead>
          <tbody>
            {matches.map((match, i) => {
              const isWin = match.winner_id === playerId;
              const opponent = match.player1_id === playerId ? match.player2_name : match.player1_name;
              return (
                <tr key={i} className="border-b border-[var(--border)] hover:bg-[var(--bg-primary)]">
                  <td className="px-4 py-2 text-sm text-[var(--text-secondary)]">{formatDate(match.date)}</td>
                  <td className="px-4 py-2 text-sm">{match.event_name}</td>
                  <td className="px-4 py-2 text-sm text-[var(--text-secondary)]">{match.round || '-'}</td>
                  <td className="px-4 py-2 text-sm">{opponent}</td>
                  <td className="px-4 py-2 text-sm text-center font-mono">{match.score}</td>
                  <td className="px-4 py-2 text-sm text-center">
                    <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                      isWin ? 'bg-green-900/50 text-green-400' : 'bg-red-900/50 text-red-400'
                    }`}>
                      {isWin ? 'W' : 'L'}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className="px-4 py-3 border-t border-[var(--border)] text-sm text-[var(--text-secondary)]">
        {matches.length} matches
      </div>
    </div>
  );
}
