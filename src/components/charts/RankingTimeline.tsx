import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid,
} from 'recharts';
import type { RankingEntry } from '../../lib/types';
import { formatDate } from '../../lib/formatters';

interface Props {
  data: RankingEntry[];
}

export default function RankingTimeline({ data }: Props) {
  const sorted = [...data].sort((a, b) => a.date.localeCompare(b.date));
  const chartData = sorted.map(e => ({ date: e.date, rank: e.rank, points: e.points }));

  if (chartData.length === 0) {
    return <div className="text-[var(--text-secondary)] text-center py-8">No ranking history available</div>;
  }

  return (
    <ResponsiveContainer width="100%" height={250}>
      <LineChart data={chartData} margin={{ top: 10, right: 20, bottom: 10, left: 10 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis
          dataKey="date"
          stroke="var(--text-secondary)"
          tick={{ fontSize: 11 }}
          tickFormatter={(d: string) => formatDate(d)}
          interval="preserveStartEnd"
        />
        <YAxis
          reversed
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
          labelFormatter={(d: any) => formatDate(String(d))}
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          formatter={(value: any) => [`#${value}`, 'Rank']}
        />
        <Line
          type="monotone"
          dataKey="rank"
          stroke="var(--accent)"
          strokeWidth={2}
          dot={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
