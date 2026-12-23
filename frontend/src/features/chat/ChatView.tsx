import { useEffect } from 'react'
import { useChat } from '../../api/useChat'
import { AnswerView } from '../answer/AnswerView'
import { Composer } from './Composer'
import { EmptyChat } from './EmptyChat'
import { Question } from './Question'
import { useStickToBottom } from './useStickToBottom'

/** One chat: questions on the right, answers on the left. Render it with `key={chatId}`. */
export function ChatView({ chatId }: { chatId: string }) {
  const { data: chat, isPending, isError } = useChat(chatId)
  const { ref, onScroll, follow } = useStickToBottom(chat)
  const turns = chat?.turns ?? []

  // A new question brings the reader back to the end
  useEffect(follow, [follow, turns.length])

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div ref={ref} onScroll={onScroll} className="flex-1 overflow-y-auto px-4 py-4">
        <div className="mx-auto flex max-w-3xl flex-col gap-6">
          {isPending && <p className="text-muted">Loading the chat</p>}
          {isError && !chat && <p className="text-fail">Could not load this chat. Trying again.</p>}
          {!isPending && !isError && turns.length === 0 && <EmptyChat />}
          {turns.map((turn) => (
            <article key={turn.id} className="flex flex-col gap-4">
              <Question text={turn.question} askedAt={turn.created_at} />
              <AnswerView turn={turn} />
            </article>
          ))}
        </div>
      </div>
      <Composer chatId={chatId} busy={turns.some((turn) => turn.active)} />
    </div>
  )
}
