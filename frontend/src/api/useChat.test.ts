import { renderHook, waitFor } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { fakeFetch, makeChat, makeTurn, withQueryClient } from '../test/fixtures'
import { chatPollInterval, POLL_MS, RECOVER_MS } from './polling'
import { useChat } from './useChat'

describe('polling', () => {
  it('runs only while an answer is being built, or after an error', () => {
    expect(chatPollInterval(makeChat(makeTurn({ active: true })), false)).toBe(POLL_MS)
    expect(chatPollInterval(makeChat(makeTurn()), false)).toBe(false)
    expect(chatPollInterval(null, false)).toBe(false)
    expect(chatPollInterval(undefined, true)).toBe(RECOVER_MS)
  })

  it('asks again until the answer is done, then stops', async () => {
    const fetch = fakeFetch([200, makeChat(makeTurn({ active: true }))], [200, makeChat(makeTurn())])

    const { result } = renderHook(() => useChat('c1'), { wrapper: withQueryClient() })

    await waitFor(() => expect(result.current.data?.turns[0].active).toBe(false), { timeout: 3000 })
    await new Promise((resolve) => setTimeout(resolve, POLL_MS * 2))
    expect(fetch).toHaveBeenCalledTimes(2)
  })
})
