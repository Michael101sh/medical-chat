import { useMutation, useQueryClient } from '@tanstack/react-query'
import { saveTurn } from './chatCache'
import { askQuestion } from './client'
import { queryKeys } from './queryKeys'

export function useAskQuestion(chatId: string) {
  const client = useQueryClient()
  return useMutation({
    mutationKey: ['ask'],
    mutationFn: ({ id, question }: { id: string; question: string }) => askQuestion(chatId, id, question),
    onSuccess: (turn) => saveTurn(client, turn),
    // The question may have been saved although the reply was lost
    onError: () => {
      // The list is what tells a new chat that the server has it after all
      void client.invalidateQueries({ queryKey: queryKeys.chats })
      void client.invalidateQueries({ queryKey: queryKeys.chat(chatId) })
    },
  })
}
