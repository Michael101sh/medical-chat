import { useMutation, useQueryClient } from '@tanstack/react-query'
import { saveTurn } from './chatCache'
import { retryTurn } from './client'
import type { RetryTarget } from './types'

export function useRetryTurn() {
  const client = useQueryClient()
  return useMutation({
    mutationKey: ['retry'],
    mutationFn: ({ turnId, target }: { turnId: string; target: RetryTarget }) => retryTurn(turnId, target),
    onSuccess: (turn) => saveTurn(client, turn),
  })
}
