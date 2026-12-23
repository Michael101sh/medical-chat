import { useChat } from '../../api/useChat'
import { AnswerView } from '../answer/AnswerView'
import { Composer } from './Composer'
import { EmptyChat } from './EmptyChat'
import { Question } from './Question'
import { useScrollToLatest } from './useScrollToLatest'

/** One chat: questions on the right, answers on the left. Render it with `key={chatId}`. */
type Props = { chatId: string; isNew: boolean; listLoading: boolean }

export function ChatView({ chatId, isNew, listLoading }: Props) {
  const { data: chat, isLoading, isError } = useChat(chatId, isNew)
  // Until the list arrives we do not know whether this chat has anything to show
  const loading = isLoading || (listLoading && !chat)
  const turns = chat?.turns ?? []
  const latest = useScrollToLatest(turns.length)

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="flex-1 overflow-y-auto px-4 py-4">
        <div className="mx-auto flex max-w-3xl flex-col gap-6">
          {loading && <p className="text-muted">Loading the chat</p>}
          {isError && !chat && <p className="text-fail">Could not load this chat. Trying again.</p>}
          {!loading && !isError && turns.length === 0 && <EmptyChat />}
          {turns.map((turn) => (
            <article
              key={turn.id}
              ref={turn === turns.at(-1) ? latest : undefined}
              className="flex flex-col gap-4"
            >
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
