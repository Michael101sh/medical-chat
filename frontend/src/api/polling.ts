import type { Chat } from './types'

export const POLL_MS = 700
export const RECOVER_MS = 3000

/** How long to wait before asking for a chat again, or false to stop. */
export function chatPollInterval(chat: Chat | null | undefined, failed: boolean): number | false {
  // After an error keep trying, so the page recovers by itself when the server is back
  if (failed) return RECOVER_MS
  return chat?.turns.some((turn) => turn.active) ? POLL_MS : false
}
