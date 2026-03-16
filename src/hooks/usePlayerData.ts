import { useQuery } from '@tanstack/react-query';
import { fetchPlayerStats } from '../lib/api';

export function usePlayerData(playerId: string) {
  return useQuery({
    queryKey: ['player', playerId],
    queryFn: () => fetchPlayerStats(playerId),
    enabled: !!playerId,
    staleTime: 1000 * 60 * 30,
  });
}
