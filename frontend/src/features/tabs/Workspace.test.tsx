import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { withQueryClient } from '../../test/fixtures'
import { Workspace } from './Workspace'

const saved = { id: 'c1', title: 'Saved chat', created_at: '2026-01-01T00:00:00Z', updated_at: '2026-01-01T00:00:00Z' }

beforeEach(() => {
  localStorage.clear()
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string) =>
      url === '/api/chats'
        ? new Response(JSON.stringify([saved]))
        : new Response('{"detail":"Chat not found"}', { status: 404 }),
    ),
  )
})

const show = () => render(<Workspace />, { wrapper: withQueryClient() })
const tabs = () => within(screen.getByRole('navigation', { name: 'Open chats' }))

describe('tabs', () => {
  it('adds, closes and remembers them', async () => {
    const first = show()
    await userEvent.click(tabs().getByRole('button', { name: 'Open a new chat' }))
    expect(tabs().getAllByRole('button', { name: /^Close/ })).toHaveLength(2)

    await userEvent.click(await screen.findByRole('button', { name: /Saved chat/ }))
    expect(tabs().getAllByRole('button', { name: /^Close/ })).toHaveLength(3)
    first.unmount()

    show()
    await userEvent.click(await tabs().findByRole('button', { name: 'Close Saved chat' }))
    expect(tabs().getAllByRole('button', { name: /^Close/ })).toHaveLength(2)
  })

  it('keeps a separate draft in each new chat, and always has a tab', async () => {
    show()
    await userEvent.type(screen.getByRole('textbox'), 'first draft')
    await userEvent.click(tabs().getByRole('button', { name: 'Open a new chat' }))
    expect((screen.getByRole('textbox') as HTMLTextAreaElement).value).toBe('')

    for (const close of tabs().getAllByRole('button', { name: /^Close/ })) await userEvent.click(close)
    expect(tabs().getAllByRole('button', { name: /^Close/ })).toHaveLength(1)
  })
})
