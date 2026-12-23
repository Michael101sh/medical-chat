import { useMutation, useQueryClient } from '@tanstack/react-query'
import { saveTurn } from './chatCache'
import { askQuestion } from './client'

export function useAskQuestion(chatId: string) {
  const client = useQueryClient()
  return useMutation({
    mutationKey: ['ask'],
    mutationFn: ({ id, question }: { id: string; question: string }) => askQuestion(chatId, id, question),
    onSuccess: (turn) => saveTurn(client, turn),
  })
}
