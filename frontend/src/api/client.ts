import type { Chat, ChatSummary, Health, RetryTarget, Turn } from './types'

const TIMEOUT_MS = 10_000

/** A failed request. The message is safe to show and to log. `status` is 0 if nothing answered. */
export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function request<T>(path: string, body?: unknown): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api${path}`, {
      method: body === undefined ? 'GET' : 'POST',
      headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    })
  } catch {
    throw new ApiError('Could not reach the server.', 0)
  }
  if (!response.ok) throw new ApiError(await errorMessage(response), response.status)
  return (await response.json()) as T
}

async function errorMessage(response: Response): Promise<string> {
  const body = (await response.json().catch(() => null)) as { detail?: unknown } | null
  // Only our own sentences. Validation details repeat what was typed, which must not be logged.
  if (typeof body?.detail === 'string') return body.detail
  return `The server could not complete the request (${response.status}).`
}

export const getHealth = () => request<Health>('/health')

export const listChats = () => request<ChatSummary[]>('/chats')

/** null for a chat that has no question yet. */
export async function getChat(chatId: string): Promise<Chat | null> {
  try {
    return await request<Chat>(`/chats/${chatId}`)
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) return null
    throw error
  }
}

/** The caller makes the ID, so sending the same question again does not pay for it twice. */
export const askQuestion = (chatId: string, id: string, question: string) =>
  request<Turn>(`/chats/${chatId}/turns`, { id, question })

export const retryTurn = (turnId: string, target: RetryTarget) =>
  request<Turn>(`/turns/${turnId}/retry`, { target })
