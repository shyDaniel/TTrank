import { useQuery } from '@tanstack/react-query';
import Fuse from 'fuse.js';
import { useMemo, useState } from 'react';
import { fetchPlayerIndex } from '../lib/api';
import type { PlayerIndex } from '../lib/types';

export function usePlayerIndex() {
  return useQuery<PlayerIndex[]>({
    queryKey: ['playerIndex'],
    queryFn: fetchPlayerIndex,
    staleTime: 1000 * 60 * 30, // 30 minutes
  });
}

export function usePlayerSearch() {
  const { data: players } = usePlayerIndex();
  const [query, setQuery] = useState('');

  const fuse = useMemo(() => {
    if (!players) return null;
    return new Fuse(players, {
      keys: ['name', 'name_zh', 'country'],
      threshold: 0.3,
      includeScore: true,
    });
  }, [players]);

  const results = useMemo(() => {
    if (!query.trim() || !fuse) return [];
    return fuse.search(query, { limit: 20 }).map(r => r.item);
  }, [query, fuse]);

  return { query, setQuery, results, players: players || [] };
}
