import { useEffect, useState } from 'react'
import { Navigate, useNavigate, useParams } from 'react-router'
import { CHAT_LIST_LIMIT, useChats } from '../../api/useChats'
import { ChatView } from '../chat/ChatView'
import { ChatHistory } from './ChatHistory'
import { TabBar } from './TabBar'
import { closeTab, isChatId, openTab } from './tabsState'
import { useTabs } from './useTabs'

/** History on the side, open chats as tabs, and the chat named in the URL. */
export function Workspace() {
  const { data: chats = [], isPending: listLoading, isSuccess: listLoaded } = useChats()
  const { tabs, setTabs, show } = useTabs()
  const { chatId = '' } = useParams()
  const navigate = useNavigate()
  const valid = isChatId(chatId)
  // The URL decides what is shown; the tabs follow it
  const { open, active } = valid ? openTab(tabs, chatId) : tabs
  useEffect(() => {
    if (valid) show(chatId)
  }, [valid, chatId, show])
  // Only matters on narrow screens, where the history is behind a button
  const [showHistory, setShowHistory] = useState(false)
  const titleOf = (id: string) => chats.find((chat) => chat.id === id)?.title ?? 'New chat'

  // The server has no chat until its first question, so there is nothing to request.
  // A full list may leave out old chats, so then we ask anyway, as we do if the list failed to load.
  const isNew =
    listLoading || (listLoaded && chats.length < CHAT_LIST_LIMIT && !chats.some((chat) => chat.id === tabs.active))

  const select = (id: string) => navigate(`/chat/${id}`)

  function openFromHistory(id: string) {
    void select(id)
    setShowHistory(false)
  }

  function close(id: string) {
    const next = closeTab({ open, active }, id)
    setTabs(next)
    if (next.active !== active) void select(next.active)
  }

  // No chat in the URL: go to the one shown last
  if (!valid) return <Navigate to={`/chat/${tabs.active}`} replace />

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
        <ChatHistory chats={chats} active={active} onSelect={openFromHistory} />
      </aside>
      <main className="flex min-h-0 min-w-0 flex-1 flex-col">
        <TabBar
          open={open}
          active={active}
          titleOf={titleOf}
          onSelect={select}
          onClose={close}
          onAdd={() => select(crypto.randomUUID())}
        />
        <ChatView key={active} chatId={active} isNew={isNew} listLoading={listLoading} />
      </main>
    </div>
  )
}
