import { useState } from 'react'
import { useChats } from '../../api/useChats'
import { ChatView } from '../chat/ChatView'
import { ChatHistory } from './ChatHistory'
import { TabBar } from './TabBar'
import { useTabs } from './useTabs'

/** History on the side, open chats as tabs, and the chat of the shown tab. */
export function Workspace() {
  const { data: chats = [] } = useChats()
  const tabs = useTabs()
  // Only matters on narrow screens, where the history is behind a button
  const [showHistory, setShowHistory] = useState(false)
  const titleOf = (id: string) => chats.find((chat) => chat.id === id)?.title ?? 'New chat'

  function openFromHistory(id: string) {
    tabs.select(id)
    setShowHistory(false)
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col md:flex-row">
      <button
        type="button"
        aria-expanded={showHistory}
        onClick={() => setShowHistory(!showHistory)}
        className="border-line bg-surface text-stain border-b px-4 py-2 text-left text-sm md:hidden"
      >
        {showHistory ? 'Hide history' : 'Show history'}
      </button>
      <aside
        className={`${showHistory ? 'block max-h-64' : 'hidden'} border-line bg-surface overflow-y-auto border-b md:block md:max-h-none md:w-64 md:shrink-0 md:border-r md:border-b-0`}
      >
        <ChatHistory chats={chats} active={tabs.active} onSelect={openFromHistory} />
      </aside>
      <main className="flex min-h-0 min-w-0 flex-1 flex-col">
        <TabBar
          open={tabs.open}
          active={tabs.active}
          titleOf={titleOf}
          onSelect={tabs.select}
          onClose={tabs.close}
          onAdd={tabs.add}
        />
        <ChatView key={tabs.active} chatId={tabs.active} />
      </main>
    </div>
  )
}
