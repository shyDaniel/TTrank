interface Props {
  label: string;
  value: string;
  subtext?: string;
  color?: string;
}

export default function StatCard({ label, value, subtext, color }: Props) {
  return (
    <div className="bg-[var(--bg-card)] border border-[var(--border)] rounded-lg p-4">
      <div className="text-[var(--text-secondary)] text-xs uppercase tracking-wider mb-1">{label}</div>
      <div className="text-2xl font-bold" style={color ? { color } : { color: 'white' }}>{value}</div>
      {subtext && <div className="text-[var(--text-secondary)] text-sm mt-1">{subtext}</div>}
    </div>
  );
}
