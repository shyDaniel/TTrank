import { useSearchParams } from 'react-router';
import { usePlayerIndex } from '../hooks/usePlayerIndex';
import { useMemo } from 'react';
import Fuse from 'fuse.js';
import PlayerCard from '../components/cards/PlayerCard';

export default function Search() {
  const [params] = useSearchParams();
  const query = params.get('q') || '';
  const { data: players } = usePlayerIndex();

  const results = useMemo(() => {
    if (!players || !query.trim()) return players || [];
    const fuse = new Fuse(players, {
      keys: ['name', 'name_zh', 'country'],
      threshold: 0.3,
    });
    return fuse.search(query, { limit: 50 }).map(r => r.item);
  }, [players, query]);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-white">
        {query ? `Search: "${query}"` : 'All Players'}
      </h1>
      <div className="text-[var(--text-secondary)] text-sm">{results.length} results</div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
        {results.map(player => (
          <PlayerCard key={player.id} player={player} />
        ))}
      </div>
    </div>
  );
}
