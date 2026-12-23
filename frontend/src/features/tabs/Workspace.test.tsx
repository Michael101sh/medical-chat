import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { makeTurn, withQueryClient } from '../../test/fixtures'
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

  it('does not ask the server about a chat until it has a question', async () => {
    // An empty tab saved earlier, as well as a new one
    localStorage.setItem('tabs', JSON.stringify({ open: ['old-empty'], active: 'old-empty' }))
    const turn = makeTurn({ active: true })
    const requested: string[] = []
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string, init?: RequestInit) => {
        requested.push(`${init?.method} ${url.replace(/[0-9a-f-]{36}/, 'ID')}`)
        if (url === '/api/chats') return new Response('[]')
        // The reply belongs to the chat the page made up
        const chatId = url.split('/')[3]
        const sent = { ...turn, chat_id: chatId }
        const body = init?.method === 'POST' ? sent : { id: chatId, title: 'Chat', turns: [sent] }
        return new Response(JSON.stringify(body))
      }),
    )
    show()
    await userEvent.click(tabs().getByRole('button', { name: 'Open a new chat' }))
    expect(requested).toEqual(['GET /api/chats'])

    await userEvent.type(screen.getByRole('textbox'), 'Does it help?{Enter}')

    // The answer is still being built, so the chat is now polled
    await waitFor(() => expect(requested).toContain('GET /api/chats/ID'), { timeout: 3000 })
  })
})
