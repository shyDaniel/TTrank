import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import type { WinRate } from '../../lib/types';
import { formatWinRate } from '../../lib/formatters';

interface Props {
  overall: WinRate;
  vsNonChinese: WinRate;
  vsChinese: WinRate;
  domestic?: WinRate | null;
}

export default function WinRateBar({ overall, vsNonChinese, vsChinese, domestic }: Props) {
  const data = [
    { name: 'Overall', rate: overall.rate, wins: overall.wins, losses: overall.losses, color: '#3b82f6' },
    { name: 'vs Non-CHN', rate: vsNonChinese.rate, wins: vsNonChinese.wins, losses: vsNonChinese.losses, color: '#22c55e' },
    { name: 'vs Chinese', rate: vsChinese.rate, wins: vsChinese.wins, losses: vsChinese.losses, color: '#DE2910' },
  ];

  if (domestic && (domestic.wins + domestic.losses) > 0) {
    data.push({ name: 'Domestic', rate: domestic.rate, wins: domestic.wins, losses: domestic.losses, color: '#f59e0b' });
  }

  return (
    <ResponsiveContainer width="100%" height={200}>
      <BarChart data={data} layout="vertical" margin={{ left: 80, right: 30 }}>
        <XAxis
          type="number"
          domain={[0, 1]}
          tickFormatter={(v: number) => formatWinRate(v)}
          stroke="var(--text-secondary)"
          tick={{ fontSize: 11 }}
        />
        <YAxis
          type="category"
          dataKey="name"
          stroke="var(--text-secondary)"
          tick={{ fontSize: 12 }}
          width={80}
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
            return [`${formatWinRate(rate ?? 0)} (${wins ?? 0}W - ${losses ?? 0}L)`, ''];
          }}
        />
        <Bar dataKey="rate" radius={[0, 4, 4, 0]}>
          {data.map((entry, i) => (
            <Cell key={i} fill={entry.color} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
