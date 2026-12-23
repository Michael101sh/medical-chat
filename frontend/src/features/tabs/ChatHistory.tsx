import type { ChatSummary } from '../../api/types'
import { formatDate } from '../answer/format'

type Props = { chats: ChatSummary[]; active: string; onSelect: (id: string) => void }

export function ChatHistory({ chats, active, onSelect }: Props) {
  return (
    <nav aria-label="Chat history" className="px-2 py-3">
      <h2 className="px-2 text-sm font-semibold">History</h2>
      {chats.length === 0 && <p className="text-muted px-2 text-sm">Your chats will appear here.</p>}
      <ul>
        {chats.map((chat) => (
          <li key={chat.id}>
            <button
              type="button"
              aria-current={chat.id === active ? 'page' : undefined}
              onClick={() => onSelect(chat.id)}
              className={`hover:bg-ground w-full rounded-md px-2 py-1.5 text-left ${
                chat.id === active ? 'bg-ground' : ''
              }`}
            >
              <span className="block truncate text-sm">{chat.title}</span>
              <span className="text-muted block text-xs">
                {chat.active ? 'Working on an answer' : formatDate(chat.updated_at)}
              </span>
            </button>
          </li>
        ))}
      </ul>
    </nav>
  )
}
