import { useState } from 'react'
import { readStored, writeStored } from '../../lib/storage'

const key = (chatId: string) => `draft:${chatId}`
const isText = (value: unknown): value is string => typeof value === 'string'

export const removeDraft = (chatId: string) => writeStored(key(chatId), null)

/** The unsent text of one chat. It survives a reload. The component must be keyed by chat. */
export function useDraft(chatId: string) {
  const [draft, setDraft] = useState(() => readStored(key(chatId), isText, ''))

  function save(text: string) {
    setDraft(text)
    writeStored(key(chatId), text || null)
  }

  return [draft, save] as const
}
