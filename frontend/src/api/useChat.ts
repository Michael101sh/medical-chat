import { useQuery } from '@tanstack/react-query'
import { useEffect } from 'react'
import { getChat } from './client'
import { trackFailedBlocks } from './failedBlocks'
import { chatPollInterval } from './polling'
import { queryKeys } from './queryKeys'

/** One chat with its answers. It polls while an answer is being built. */
export function useChat(chatId: string) {
  const query = useQuery({
    queryKey: queryKeys.chat(chatId),
    queryFn: () => getChat(chatId),
    refetchInterval: (current) => chatPollInterval(current.state.data, current.state.status === 'error'),
  })

  useEffect(() => {
    if (query.data) trackFailedBlocks(query.data)
  }, [query.data])

  return query
}
