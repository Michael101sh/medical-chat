import type { QueryClient } from '@tanstack/react-query'
import { queryKeys } from './queryKeys'
import type { Chat, Turn } from './types'

export function withTurn(chat: Chat | null | undefined, turn: Turn): Chat {
  if (!chat) return { id: turn.chat_id, title: turn.question, turns: [turn] }
  const known = chat.turns.some((t) => t.id === turn.id)
  const turns = known ? chat.turns.map((t) => (t.id === turn.id ? turn : t)) : [...chat.turns, turn]
  return { ...chat, turns }
}

/** Show a turn the server just returned, without waiting for the next poll. */
export async function saveTurn(client: QueryClient, turn: Turn): Promise<void> {
  const queryKey = queryKeys.chat(turn.chat_id)
  // A request already on its way holds the older chat and would overwrite this
  await client.cancelQueries({ queryKey })
  client.setQueryData<Chat | null>(queryKey, (chat) => withTurn(chat, turn))
  void client.invalidateQueries({ queryKey: queryKeys.chats })
}
