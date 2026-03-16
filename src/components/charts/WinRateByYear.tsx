import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid,
} from 'recharts';
import type { WinRate } from '../../lib/types';
import { formatWinRate } from '../../lib/formatters';

interface Props {
  data: Record<string, WinRate>;
}

export default function WinRateByYear({ data }: Props) {
  const chartData = Object.entries(data)
    .filter(([year]) => year !== 'unknown')
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([year, wr]) => ({
      year,
      rate: wr.rate,
      wins: wr.wins,
      losses: wr.losses,
      total: wr.wins + wr.losses,
    }));

  if (chartData.length === 0) {
    return <div className="text-[var(--text-secondary)] text-center py-8">No yearly data</div>;
  }

  return (
    <ResponsiveContainer width="100%" height={250}>
      <LineChart data={chartData} margin={{ top: 10, right: 20, bottom: 10, left: 10 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis dataKey="year" stroke="var(--text-secondary)" tick={{ fontSize: 11 }} />
        <YAxis
          domain={[0, 1]}
          tickFormatter={(v: number) => formatWinRate(v)}
          stroke="var(--text-secondary)"
          tick={{ fontSize: 11 }}
        />
        <Tooltip
          contentStyle={{
            background: 'var(--bg-secondary)',
            border: '1px solid var(--border)',
            borderRadius: '8px',
            color: 'var(--text-primary)',
          }}
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          formatter={(_: any, __: any, props: any) => {
            const { wins, losses, rate } = props.payload || {};
            return [`${formatWinRate(rate ?? 0)} (${wins ?? 0}W - ${losses ?? 0}L)`, 'Win Rate'];
          }}
        />
        <Line
          type="monotone"
          dataKey="rate"
          stroke="#22c55e"
          strokeWidth={2}
          dot={{ r: 3, fill: '#22c55e' }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
