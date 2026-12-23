import { useEffect, useState } from 'react'
import { readStored, writeStored } from '../../lib/storage'
import { closeTab, isTabs, newTabs, openTab } from './tabsState'

const KEY = 'tabs'

/** Which chats are open as tabs. Remembered across reloads. */
export function useTabs() {
  const [tabs, setTabs] = useState(() => readStored(KEY, isTabs, null) ?? newTabs())

  useEffect(() => writeStored(KEY, tabs), [tabs])

  return {
    ...tabs,
    select: (id: string) => setTabs((current) => openTab(current, id)),
    close: (id: string) => setTabs((current) => closeTab(current, id)),
    add: () => setTabs((current) => openTab(current, crypto.randomUUID())),
  }
}
