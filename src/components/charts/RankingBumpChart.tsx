import { useMemo } from 'react';
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid,
} from 'recharts';
import type { RankingEntry } from '../../lib/types';
import { getPlayerColor } from '../../lib/constants';

interface Props {
  data: RankingEntry[];
  topN?: number;
}

interface ChartPoint {
  date: string;
  [playerName: string]: number | string;
}

export default function RankingBumpChart({ data, topN = 15 }: Props) {
  const { chartData, playerNames, playerColors } = useMemo(() => {
    // Group by date
    const byDate = new Map<string, RankingEntry[]>();
    for (const entry of data) {
      const existing = byDate.get(entry.date) || [];
      existing.push(entry);
      byDate.set(entry.date, existing);
    }

    // Find top N players (those with best ever rank)
    const bestRank = new Map<string, { rank: number; name: string; country: string }>();
    for (const entry of data) {
      const current = bestRank.get(entry.player_name);
      if (!current || entry.rank < current.rank) {
        bestRank.set(entry.player_name, { rank: entry.rank, name: entry.player_name, country: entry.country });
      }
    }

    const topPlayers = [...bestRank.entries()]
      .sort((a, b) => a[1].rank - b[1].rank)
      .slice(0, topN);
    const names = topPlayers.map(([name]) => name);
    const nameSet = new Set(names);

    // Build chart data
    const dates = [...byDate.keys()].sort();
    const points: ChartPoint[] = dates.map(date => {
      const point: ChartPoint = { date };
      const entries = byDate.get(date) || [];
      for (const entry of entries) {
        if (nameSet.has(entry.player_name)) {
          point[entry.player_name] = entry.rank;
        }
      }
      return point;
    });

    const colors: Record<string, string> = {};
    for (const [name, info] of topPlayers) {
      colors[name] = getPlayerColor(info.country);
    }

    return { chartData: points, playerNames: names, playerColors: colors };
  }, [data, topN]);

  if (chartData.length === 0) {
    return <div className="text-[var(--text-secondary)] text-center py-8">No ranking data available</div>;
  }

  return (
    <ResponsiveContainer width="100%" height={400}>
      <LineChart data={chartData} margin={{ top: 10, right: 20, bottom: 10, left: 10 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis
          dataKey="date"
          stroke="var(--text-secondary)"
          tick={{ fontSize: 11 }}
          interval="preserveStartEnd"
        />
        <YAxis
          reversed
          domain={[1, topN]}
          stroke="var(--text-secondary)"
          tick={{ fontSize: 11 }}
          label={{ value: 'Rank', angle: -90, position: 'insideLeft', fill: 'var(--text-secondary)' }}
        />
        <Tooltip
          contentStyle={{
            background: 'var(--bg-secondary)',
            border: '1px solid var(--border)',
            borderRadius: '8px',
            color: 'var(--text-primary)',
          }}
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          formatter={(value: any, name: any) => [`#${value}`, name]}
        />
        {playerNames.map(name => (
          <Line
            key={name}
            type="monotone"
            dataKey={name}
            stroke={playerColors[name] || '#6B7280'}
            strokeWidth={2}
            dot={false}
            connectNulls
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
