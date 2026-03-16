import { useMemo } from 'react';
import { usePlayerIndex } from '../hooks/usePlayerIndex';
import { useRankingData } from '../hooks/useRankingData';
import RankingBumpChart from '../components/charts/RankingBumpChart';
import PlayerCard from '../components/cards/PlayerCard';
import StatCard from '../components/cards/StatCard';
import { CHINESE_ASSOCIATIONS } from '../lib/constants';

export default function Dashboard() {
  const { data: players, isLoading: playersLoading } = usePlayerIndex();
  const currentYear = new Date().getFullYear().toString();
  const { data: rankings } = useRankingData(currentYear);

  const stats = useMemo(() => {
    if (!players) return null;
    const top10 = players.filter(p => p.current_rank && p.current_rank <= 10);
    const chineseInTop10 = top10.filter(p => CHINESE_ASSOCIATIONS.has(p.country)).length;
    const totalActive = players.filter(p => p.is_active).length;
    const topPlayer = players.find(p => p.current_rank === 1);
    return { top10, chineseInTop10, totalActive, topPlayer };
  }, [players]);

  if (playersLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-[var(--text-secondary)]">Loading rankings data...</div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Hero */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2">Men's Singles Rankings</h1>
        <p className="text-[var(--text-secondary)]">
          ITTF World Rankings - Single Source of Truth for Table Tennis
        </p>
      </div>

      {/* Quick Stats */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard
            label="World #1"
            value={stats.topPlayer?.name || '-'}
            subtext={stats.topPlayer?.country}
            color="var(--accent)"
          />
          <StatCard
            label="Chinese in Top 10"
            value={`${stats.chineseInTop10}/10`}
            subtext="Chinese dominance index"
            color="var(--china-red)"
          />
          <StatCard
            label="Ranked Players"
            value={players?.length.toString() || '0'}
            subtext="Men's singles"
          />
          <StatCard
            label="Active Players"
            value={stats.totalActive.toString()}
            subtext="Currently competing"
          />
        </div>
      )}

      {/* Ranking Chart */}
      {rankings && rankings.length > 0 && (
        <div className="bg-[var(--bg-card)] border border-[var(--border)] rounded-lg p-6">
          <h2 className="text-lg font-semibold text-white mb-4">Current Rankings - Top 15</h2>
          <RankingBumpChart data={rankings} topN={15} />
        </div>
      )}

      {/* Top Players Grid */}
      {stats && (
        <div>
          <h2 className="text-lg font-semibold text-white mb-4">Top 12 Players</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {players?.filter(p => p.current_rank && p.current_rank <= 12)
              .sort((a, b) => (a.current_rank || 999) - (b.current_rank || 999))
              .map(player => (
                <PlayerCard key={player.id} player={player} />
              ))}
          </div>
        </div>
      )}

      {/* Full Current Rankings Table */}
      {rankings && rankings.length > 0 && (
        <div className="bg-[var(--bg-card)] border border-[var(--border)] rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-[var(--border)]">
            <h2 className="text-lg font-semibold text-white">Full Rankings</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-[var(--border)]">
                  <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Rank</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Player</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Country</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-[var(--text-secondary)] uppercase">Points</th>
                </tr>
              </thead>
              <tbody>
                {rankings.sort((a, b) => a.rank - b.rank).map(entry => (
                  <tr key={entry.player_id} className="border-b border-[var(--border)] hover:bg-[var(--bg-primary)]">
                    <td className="px-4 py-2 text-sm font-mono">{entry.rank}</td>
                    <td className="px-4 py-2">
                      <a href={`#/player/${entry.player_id}`} className="text-sm font-medium">
                        {entry.player_name}
                      </a>
                    </td>
                    <td className="px-4 py-2 text-sm text-[var(--text-secondary)]">{entry.country}</td>
                    <td className="px-4 py-2 text-sm text-right font-mono">{entry.points.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
