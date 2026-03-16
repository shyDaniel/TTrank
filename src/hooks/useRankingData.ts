import { useQuery } from '@tanstack/react-query';
import { fetchRankings } from '../lib/api';

export function useRankingData(year: string) {
  return useQuery({
    queryKey: ['rankings', year],
    queryFn: () => fetchRankings(year),
    staleTime: 1000 * 60 * 30,
  });
}
