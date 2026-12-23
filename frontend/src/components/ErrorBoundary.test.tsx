import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { ErrorBoundary } from './ErrorBoundary'

function Crash(): never {
  throw new Error('boom')
}

describe('ErrorBoundary', () => {
  it('offers a reload and logs the crash', () => {
    const log = vi.spyOn(console, 'log').mockImplementation(() => {})
    vi.spyOn(console, 'error').mockImplementation(() => {})

    render(
      <ErrorBoundary>
        <Crash />
      </ErrorBoundary>,
    )

    expect(screen.getByRole('button', { name: 'Reload page' })).toBeTruthy()
    expect(log.mock.calls[0][1]).toMatchObject({ message: 'boom', place: 'page crash' })
  })
})
