import { useState, useMemo } from 'react';
import { useRankingData } from '../hooks/useRankingData';
import { countryFlag } from '../lib/formatters';

export default function Rankings() {
  const currentYear = new Date().getFullYear();
  const [year, setYear] = useState(currentYear.toString());
  const [countryFilter, setCountryFilter] = useState('');
  const { data: rankings, isLoading } = useRankingData(year);

  const years = useMemo(() => {
    const ys = [];
    for (let y = currentYear; y >= 2001; y--) {
      ys.push(y.toString());
    }
    return ys;
  }, [currentYear]);

  const filtered = useMemo(() => {
    if (!rankings) return [];
    let data = [...rankings].sort((a, b) => a.rank - b.rank);
    if (countryFilter) {
      data = data.filter(e => e.country === countryFilter);
    }
    return data;
  }, [rankings, countryFilter]);

  const countries = useMemo(() => {
    if (!rankings) return [];
    const set = new Set(rankings.map(r => r.country));
    return [...set].sort();
  }, [rankings]);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-4">
        <h1 className="text-2xl font-bold text-white">World Rankings</h1>

        <div className="flex items-center gap-3">
          <select
            value={year}
            onChange={e => setYear(e.target.value)}
            className="bg-[var(--bg-secondary)] border border-[var(--border)] rounded-lg px-3 py-1.5 text-sm text-[var(--text-primary)]"
          >
            {years.map(y => (
              <option key={y} value={y}>{y}</option>
            ))}
          </select>

          <select
            value={countryFilter}
            onChange={e => setCountryFilter(e.target.value)}
            className="bg-[var(--bg-secondary)] border border-[var(--border)] rounded-lg px-3 py-1.5 text-sm text-[var(--text-primary)]"
          >
            <option value="">All Countries</option>
            {countries.map(c => (
              <option key={c} value={c}>{countryFlag(c)} {c}</option>
            ))}
          </select>
        </div>
      </div>

      {isLoading ? (
        <div className="text-center py-10 text-[var(--text-secondary)]">Loading...</div>
      ) : (
        <div className="bg-[var(--bg-card)] border border-[var(--border)] rounded-lg overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-[var(--border)]">
                  <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase w-16">Rank</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase">Player</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase w-24">Country</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-[var(--text-secondary)] uppercase w-24">Points</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map(entry => (
                  <tr key={`${entry.player_id}-${entry.rank}`} className="border-b border-[var(--border)] hover:bg-[var(--bg-primary)] transition-colors">
                    <td className="px-4 py-2.5 text-sm font-mono font-bold text-white">{entry.rank}</td>
                    <td className="px-4 py-2.5">
                      <a href={`#/player/${entry.player_id}`} className="text-sm font-medium">
                        {countryFlag(entry.country)} {entry.player_name}
                      </a>
                    </td>
                    <td className="px-4 py-2.5 text-sm text-[var(--text-secondary)]">{entry.country}</td>
                    <td className="px-4 py-2.5 text-sm text-right font-mono">{entry.points.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="px-4 py-3 border-t border-[var(--border)] text-sm text-[var(--text-secondary)]">
            Showing {filtered.length} players
          </div>
        </div>
      )}
    </div>
  );
}
