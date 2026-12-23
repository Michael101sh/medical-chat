import { MutationCache, QueryCache, QueryClient } from '@tanstack/react-query'
import { trackError } from '../lib/trackError'
import { ApiError } from './client'

export function createQueryClient(): QueryClient {
  return new QueryClient({
    queryCache: new QueryCache({
      onError: (error, query) => trackError(error, { place: `load ${query.queryKey.join(' ')}` }),
    }),
    mutationCache: new MutationCache({
      onError: (error, _variables, _result, mutation) =>
        trackError(error, { place: String(mutation.options.mutationKey ?? 'save') }),
    }),
    defaultOptions: {
      queries: {
        // A 4xx answer will not change by asking again
        retry: (count, error) => count < 2 && !(error instanceof ApiError && error.status >= 400 && error.status < 500),
      },
    },
  })
}
