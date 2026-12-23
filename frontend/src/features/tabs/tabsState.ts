export type Tabs = { open: string[]; active: string }

export function newTabs(): Tabs {
  const id = crypto.randomUUID()
  return { open: [id], active: id }
}

export function isTabs(value: unknown): value is Tabs {
  const tabs = value as Tabs | null
  return (
    Array.isArray(tabs?.open) && tabs.open.every((id) => typeof id === 'string') && tabs.open.includes(tabs.active)
  )
}

/** Opens a chat in its tab, adding the tab if needed. */
export function openTab({ open }: Tabs, id: string): Tabs {
  return { open: open.includes(id) ? open : [...open, id], active: id }
}

/** Closing the shown tab moves to its neighbour. There is always at least one tab. */
export function closeTab({ open, active }: Tabs, id: string): Tabs {
  const rest = open.filter((other) => other !== id)
  if (rest.length === 0) return newTabs()
  if (id !== active) return { open: rest, active }
  return { open: rest, active: rest[Math.min(open.indexOf(id), rest.length - 1)] }
}
