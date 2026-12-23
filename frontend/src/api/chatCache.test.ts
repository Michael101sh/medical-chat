import { describe, expect, it } from 'vitest'
import { makeChat, makeTurn } from '../test/fixtures'
import { withTurn } from './chatCache'

describe('withTurn', () => {
  it('starts a chat with its first turn', () => {
    expect(withTurn(null, makeTurn()).turns).toHaveLength(1)
  })

  it('adds a new turn and replaces a known one', () => {
    const chat = makeChat(makeTurn())
    expect(withTurn(chat, makeTurn({ id: 't2' })).turns.map((t) => t.id)).toEqual(['t1', 't2'])
    expect(withTurn(chat, makeTurn({ active: true })).turns).toEqual([makeTurn({ active: true })])
  })
})
