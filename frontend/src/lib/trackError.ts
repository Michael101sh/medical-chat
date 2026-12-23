/** Where an error happened. There is deliberately no field for the question: it can hold patient details. */
export type ErrorContext = {
  place: string
  chatId?: string
  turnId?: string
}

/** Every error in the page goes through here. A tracking service can later replace the body. */
export function trackError(error: unknown, context: ErrorContext): void {
  const message = error instanceof Error ? error.message : String(error)
  console.log('[error]', { message, ...context, at: new Date().toISOString() }, error)
}
