import { useQuery } from '@tanstack/react-query'
import { listChats } from './client'
import { queryKeys } from './queryKeys'

export function useChats() {
  return useQuery({ queryKey: queryKeys.chats, queryFn: listChats })
}
