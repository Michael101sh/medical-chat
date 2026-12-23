type Props = {
  open: string[]
  active: string
  titleOf: (id: string) => string
  onSelect: (id: string) => void
  onClose: (id: string) => void
  onAdd: () => void
}

export function TabBar({ open, active, titleOf, onSelect, onClose, onAdd }: Props) {
  return (
    <nav aria-label="Open chats" className="border-line flex gap-1 overflow-x-auto border-b px-2 pt-2">
      {open.map((id) => (
        <div
          key={id}
          className={`flex max-w-56 shrink-0 items-center rounded-t-md border border-b-0 ${
            id === active ? 'border-line bg-surface font-medium' : 'text-muted border-transparent'
          }`}
        >
          <button
            type="button"
            aria-current={id === active ? 'page' : undefined}
            onClick={() => onSelect(id)}
            className="truncate py-1.5 pr-1 pl-3 text-sm"
          >
            {titleOf(id)}
          </button>
          <button
            type="button"
            aria-label={`Close ${titleOf(id)}`}
            onClick={() => onClose(id)}
            className="text-muted hover:text-ink px-2 py-1.5"
          >
            ×
          </button>
        </div>
      ))}
      <button type="button" aria-label="Open a new chat" onClick={onAdd} className="text-stain shrink-0 px-3 py-1.5">
        +
      </button>
    </nav>
  )
}
