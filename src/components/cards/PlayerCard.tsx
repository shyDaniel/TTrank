import { Link } from 'react-router';
import type { PlayerIndex } from '../../lib/types';
import { countryFlag, formatRank } from '../../lib/formatters';

interface Props {
  player: PlayerIndex;
}

export default function PlayerCard({ player }: Props) {
  return (
    <Link
      to={`/player/${player.id}`}
      className="block bg-[var(--bg-card)] border border-[var(--border)] rounded-lg p-4 hover:border-[var(--accent)] transition-colors hover:no-underline"
    >
      <div className="flex items-center gap-3">
        <span className="text-2xl">{countryFlag(player.country)}</span>
        <div className="min-w-0">
          <div className="text-white font-medium truncate">{player.name}</div>
          <div className="text-[var(--text-secondary)] text-xs">
            {player.country}
            {player.name_zh && <span className="ml-2">{player.name_zh}</span>}
          </div>
        </div>
        <div className="ml-auto text-right">
          <div className="text-lg font-bold text-white">{formatRank(player.current_rank)}</div>
          {player.highest_rank && player.highest_rank !== player.current_rank && (
            <div className="text-[var(--text-secondary)] text-xs">
              Best: {formatRank(player.highest_rank)}
            </div>
          )}
        </div>
      </div>
    </Link>
  );
}
