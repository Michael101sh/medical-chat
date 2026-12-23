import { useQuery } from '@tanstack/react-query'
import { useEffect } from 'react'
import { getChat } from './client'
import { trackFailedBlocks } from './failedBlocks'
import { chatPollInterval } from './polling'
import { queryKeys } from './queryKeys'

/**
 * One chat with its answers. It polls while an answer is being built.
 * A new chat is not requested until it has a question, because the server does not have it yet.
 */
export function useChat(chatId: string, isNew = false) {
  const query = useQuery({
    queryKey: queryKeys.chat(chatId),
    queryFn: () => getChat(chatId),
    enabled: (current) => !isNew || current.state.data != null,
    refetchInterval: (current) => chatPollInterval(current.state.data, current.state.status === 'error'),
  })

  useEffect(() => {
    if (query.data) trackFailedBlocks(query.data)
  }, [query.data])

  return query
}
