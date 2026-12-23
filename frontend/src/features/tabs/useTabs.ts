import { useCallback, useEffect, useState } from 'react'
import { readStored, writeStored } from '../../lib/storage'
import { isTabs, newTabs, openTab, type Tabs } from './tabsState'

const KEY = 'tabs'

/** Which chats are open as tabs, and which was shown last. Remembered across reloads. */
export function useTabs() {
  const [tabs, setTabs] = useState<Tabs>(() => readStored(KEY, isTabs, null) ?? newTabs())

  useEffect(() => writeStored(KEY, tabs), [tabs])

  const show = useCallback((id: string) => setTabs((current) => openTab(current, id)), [])

  return { tabs, setTabs, show }
}
