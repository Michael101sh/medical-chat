import { QueryClientProvider } from '@tanstack/react-query'
import type { ReactNode } from 'react'
import { vi } from 'vitest'
import { createQueryClient } from '../api/queryClient'
import type { Chat, Turn } from '../api/types'

export function makeTurn(overrides: Partial<Turn> = {}): Turn {
  return {
    id: 't1',
    chat_id: 'c1',
    question: 'Does it help?',
    created_at: '2026-01-01T00:00:00Z',
    active: false,
    bottom_line: { status: 'done', stage: null, segments: [], supported: false, message: null },
    studies: { status: 'done', items: [], message: null },
    trials: {
      status: 'done',
      items: [],
      available: 0,
      ranked: true,
      fetched_at: null,
      stale: false,
      attempt: 1,
      max_attempts: 4,
      message: null,
    },
    ...overrides,
  }
}

export const makeChat = (...turns: Turn[]): Chat => ({ id: 'c1', title: 'Chat', turns })

/** Replaces fetch with replies given in order. The last one repeats. */
export function fakeFetch(...replies: Array<[status: number, body: unknown]>) {
  let call = 0
  const mock = vi.fn(async (_url: string, _init?: RequestInit) => {
    const [status, body] = replies[Math.min(call++, replies.length - 1)]
    return new Response(JSON.stringify(body), { status })
  })
  vi.stubGlobal('fetch', mock)
  return mock
}

export function withQueryClient() {
  const client = createQueryClient()
  client.setDefaultOptions({ queries: { retry: false } })
  return ({ children }: { children: ReactNode }) => (
    <QueryClientProvider client={client}>{children}</QueryClientProvider>
  )
}
