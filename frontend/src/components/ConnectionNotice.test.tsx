import { render, screen, waitFor } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { fakeFetch, withQueryClient } from '../test/fixtures'
import { ConnectionNotice } from './ConnectionNotice'

describe('ConnectionNotice', () => {
  it('says when the server cannot be reached, and logs it', async () => {
    const log = vi.spyOn(console, 'log').mockImplementation(() => {})
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))

    render(<ConnectionNotice />, { wrapper: withQueryClient() })

    await waitFor(() => expect(screen.getByRole('status').textContent).toContain('Cannot reach'))
    expect(log.mock.calls[0][1]).toMatchObject({ place: 'load health' })
  })

  it('stays empty when all is well', async () => {
    const fetch = fakeFetch([200, { status: 'ok', articles: 1, claude_key_set: true }])

    render(<ConnectionNotice />, { wrapper: withQueryClient() })

    await waitFor(() => expect(fetch).toHaveBeenCalled())
    expect(screen.getByRole('status').textContent).toBe('')
  })
})
