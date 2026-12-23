import { trackError } from '../lib/trackError'
import type { Chat } from './types'

/** Logs each block that failed, once, although polling returns it again and again. */
export function createFailedBlockTracker() {
  const reported = new Set<string>()

  return (chat: Chat) => {
    for (const turn of chat.turns) {
      for (const block of ['bottom_line', 'studies', 'trials'] as const) {
        const key = `${turn.id} ${block}`
        if (turn[block].status !== 'failed') {
          // Forget it, so a retry that fails again is logged again
          reported.delete(key)
        } else if (!reported.has(key)) {
          reported.add(key)
          trackError(turn[block].message ?? 'failed', { place: block, chatId: chat.id, turnId: turn.id })
        }
      }
    }
  }
}

export const trackFailedBlocks = createFailedBlockTracker()
