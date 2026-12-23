import { useQuery } from '@tanstack/react-query'
import { listChats } from './client'
import { RECOVER_MS } from './polling'
import { queryKeys } from './queryKeys'

/** The server returns at most this many chats, newest first. */
export const CHAT_LIST_LIMIT = 100

export function useChats() {
  return useQuery({
    queryKey: queryKeys.chats,
    queryFn: listChats,
    // Keeps the "working" mark right for chats that are not on screen, and recovers after an error
    refetchInterval: (query) =>
      query.state.status === 'error' || query.state.data?.some((chat) => chat.active) ? RECOVER_MS : false,
  })
}
