import { trackError } from './trackError'

/** Errors that no component or request caught. */
export function trackUncaughtErrors(): void {
  window.addEventListener('error', (event) => trackError(event.error ?? event.message, { place: 'window' }))
  window.addEventListener('unhandledrejection', (event) => trackError(event.reason, { place: 'promise' }))
}
