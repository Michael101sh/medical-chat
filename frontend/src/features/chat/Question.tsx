import { formatDate } from '../answer/format'

export function Question({ text, askedAt }: { text: string; askedAt: string }) {
  return (
    <div className="flex flex-col items-end">
      <p className="bg-stain max-w-[85%] rounded-2xl rounded-br-sm px-4 py-2 break-words whitespace-pre-wrap text-white">
        {text}
      </p>
      <time dateTime={askedAt} className="text-muted mt-1 text-xs">
        {formatDate(askedAt)}
      </time>
    </div>
  )
}
