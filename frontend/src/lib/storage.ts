import { trackError } from './trackError'

// localStorage can be full or blocked. The page must keep working without it.

export function readStored<T>(key: string, isValid: (value: unknown) => value is T, fallback: T): T {
  try {
    const value: unknown = JSON.parse(localStorage.getItem(key) ?? 'null')
    return isValid(value) ? value : fallback
  } catch (error) {
    trackError(error, { place: 'read storage' })
    return fallback
  }
}

/** `null` removes the value. */
export function writeStored(key: string, value: unknown): void {
  try {
    if (value === null) localStorage.removeItem(key)
    else localStorage.setItem(key, JSON.stringify(value))
  } catch (error) {
    trackError(error, { place: 'write storage' })
  }
}
