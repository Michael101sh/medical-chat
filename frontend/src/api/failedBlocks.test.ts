import { describe, expect, it, vi } from 'vitest'
import { makeChat, makeTurn } from '../test/fixtures'
import { createFailedBlockTracker } from './failedBlocks'

const failed = makeTurn({
  question: 'patient details',
  studies: { status: 'failed', items: [], message: 'Search failed' },
})

describe('failed blocks', () => {
  it('are logged once each, without the question', () => {
    const log = vi.spyOn(console, 'log').mockImplementation(() => {})
    const track = createFailedBlockTracker()

    track(makeChat(failed))
    track(makeChat(failed))

    expect(log).toHaveBeenCalledTimes(1)
    expect(log.mock.calls[0][1]).toMatchObject({ message: 'Search failed', place: 'studies', turnId: 't1' })
    expect(JSON.stringify(log.mock.calls)).not.toContain('patient')
  })

  it('are logged again if a retry fails too', () => {
    const log = vi.spyOn(console, 'log').mockImplementation(() => {})
    const track = createFailedBlockTracker()

    track(makeChat(failed))
    track(makeChat(makeTurn()))
    track(makeChat(failed))

    expect(log).toHaveBeenCalledTimes(2)
  })
})
