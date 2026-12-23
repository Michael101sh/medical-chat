import { useQuery } from '@tanstack/react-query'
import { getHealth } from './client'
import { RECOVER_MS } from './polling'
import { queryKeys } from './queryKeys'

export function useHealth() {
  return useQuery({
    queryKey: queryKeys.health,
    queryFn: getHealth,
    refetchInterval: (query) => (query.state.status === 'error' ? RECOVER_MS : 30_000),
  })
}
