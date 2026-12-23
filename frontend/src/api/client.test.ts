import { describe, expect, it, vi } from 'vitest'
import { fakeFetch } from '../test/fixtures'
import { askQuestion, getChat } from './client'

describe('API client', () => {
  it('treats a chat that does not exist yet as empty', async () => {
    fakeFetch([404, { detail: 'Chat not found' }])
    await expect(getChat('c1')).resolves.toBeNull()
  })

  it("passes on the server's own sentence", async () => {
    fakeFetch([409, { detail: 'This chat is still working on the previous question' }])
    await expect(askQuestion('c1', 't1', 'Question')).rejects.toMatchObject({
      status: 409,
      message: 'This chat is still working on the previous question',
    })
  })

  it('never puts the question into an error', async () => {
    fakeFetch([422, { detail: [{ input: 'patient details' }] }])
    const error = await askQuestion('c1', 't1', 'patient details').catch((e: Error) => e)
    expect((error as Error).message).not.toContain('patient')
  })

  it('reports a server that cannot be reached', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
    await expect(getChat('c1')).rejects.toMatchObject({ status: 0 })
  })
})
