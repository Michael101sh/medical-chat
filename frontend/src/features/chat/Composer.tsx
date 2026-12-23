import { useRef, type FormEvent, type KeyboardEvent } from 'react'
import { useAskQuestion } from '../../api/useAskQuestion'
import { removeDraft, useDraft } from './useDraft'

const MIN_LENGTH = 3
const MAX_LENGTH = 2000

type Props = { chatId: string; busy: boolean }

export function Composer({ chatId, busy }: Props) {
  const [draft, setDraft] = useDraft(chatId)
  const ask = useAskQuestion(chatId)
  // Sending the same text again after a lost reply keeps its ID, so it is not answered twice
  const lastSent = useRef<{ id: string; question: string } | null>(null)
  const question = draft.trim()
  const canSend = !busy && !ask.isPending && question.length >= MIN_LENGTH

  async function send() {
    if (!canSend) return
    if (lastSent.current?.question !== question) lastSent.current = { id: crypto.randomUUID(), question }
    try {
      await ask.mutateAsync(lastSent.current)
    } catch {
      return // the message is shown below, and the text stays in the box
    }
    // The same words asked again later are a new question
    lastSent.current = null
    // Removed from storage first: this still runs if the user has moved to another tab
    removeDraft(chatId)
    setDraft('')
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault()
    void send()
  }

  function onKeyDown(event: KeyboardEvent) {
    // isComposing: Enter is choosing a character in an input method, not sending
    if (event.key !== 'Enter' || event.shiftKey || event.nativeEvent.isComposing) return
    event.preventDefault()
    void send()
  }

  return (
    <form onSubmit={onSubmit} className="border-line bg-surface border-t px-4 py-3">
      <div className="mx-auto max-w-3xl">
        {ask.isError && (
          <p role="alert" className="text-fail mb-2 text-sm">
            {ask.error.message} Your text is still here.
          </p>
        )}
        <div className="flex items-end gap-2">
          <textarea
            aria-label="Your question"
            rows={2}
            maxLength={MAX_LENGTH}
            value={draft}
            readOnly={ask.isPending}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={onKeyDown}
            placeholder="Ask about treating glioblastoma, type 2 diabetes, heart failure or sepsis"
            className="border-line field-sizing-content max-h-40 min-h-14 flex-1 resize-none rounded-lg border px-3 py-2"
          />
          <button
            type="submit"
            disabled={!canSend}
            className="bg-stain rounded-lg px-4 py-2 font-medium text-white disabled:opacity-40"
          >
            Ask
          </button>
        </div>
        <p className="text-muted mt-1 text-xs">
          {busy ? 'You can ask the next question when this answer is ready.' : 'Enter to send, Shift+Enter for a new line.'}
        </p>
      </div>
    </form>
  )
}
