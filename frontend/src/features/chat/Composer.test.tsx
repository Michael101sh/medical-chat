import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fakeFetch, makeTurn, withQueryClient } from '../../test/fixtures'
import { Composer } from './Composer'

const show = (busy = false, chatId = 'c1') =>
  render(<Composer chatId={chatId} busy={busy} />, { wrapper: withQueryClient() })
const box = () => screen.getByRole('textbox') as HTMLTextAreaElement

beforeEach(() => localStorage.clear())

describe('Composer', () => {
  it('sends on Enter, adds a line on Shift+Enter, and clears the draft once accepted', async () => {
    const fetch = fakeFetch([202, makeTurn()])
    show()

    await userEvent.type(box(), 'First{Shift>}{Enter}{/Shift}Second')
    expect(box().value).toBe('First\nSecond')
    await userEvent.keyboard('{Enter}')

    await waitFor(() => expect(box().value).toBe(''))
    expect(fetch).toHaveBeenCalledTimes(1)
    expect(localStorage.getItem('draft:c1')).toBeNull()
  })

  it('treats the same words asked again as a new question', async () => {
    const fetch = fakeFetch([202, makeTurn()])
    show()

    await userEvent.type(box(), 'Does it help?{Enter}')
    await waitFor(() => expect(box().value).toBe(''))
    await userEvent.type(box(), 'Does it help?{Enter}')
    await waitFor(() => expect(fetch).toHaveBeenCalledTimes(2))

    expect(fetch.mock.calls[1][1]?.body).not.toBe(fetch.mock.calls[0][1]?.body)
  })

  it('keeps one draft per chat across a reload', async () => {
    const first = show()
    await userEvent.type(box(), 'unsent')
    first.unmount()

    show(false, 'c2').unmount()
    show()
    expect(box().value).toBe('unsent')
  })

  it('keeps the text when sending fails, and reuses the ID on the next try', async () => {
    vi.spyOn(console, 'log').mockImplementation(() => {})
    const fetch = fakeFetch([500, {}])
    show()

    await userEvent.type(box(), 'Does it help?{Enter}')
    await screen.findByRole('alert')
    await userEvent.keyboard('{Enter}')
    await waitFor(() => expect(fetch).toHaveBeenCalledTimes(2))

    expect(box().value).toBe('Does it help?')
    expect(fetch.mock.calls[1][1]?.body).toBe(fetch.mock.calls[0][1]?.body)
  })

  it('does not send while an answer is running', async () => {
    const fetch = fakeFetch([202, makeTurn()])
    show(true)
    await userEvent.type(box(), 'Another question{Enter}')
    expect(fetch).not.toHaveBeenCalled()
  })
})
