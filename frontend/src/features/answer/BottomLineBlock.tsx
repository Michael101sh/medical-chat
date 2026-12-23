import { Fragment } from 'react'
import type { BottomLine, Citation } from '../../api/types'
import { stageText } from './format'
import { RetryButton } from './RetryButton'
import { Waiting } from './Waiting'

type Props = {
  block: BottomLine
  papers: number
  onCite: (citation: Citation) => void
  onRetry: () => void
  retryDisabled: boolean
}

export function BottomLineBlock({ block, papers, onCite, onRetry, retryDisabled }: Props) {
  return (
    <section aria-label="Bottom line" className="border-stain bg-surface rounded-r-lg border-l-4 px-4 py-3 shadow-sm">
      <h2 className="text-stain mb-1 text-sm font-semibold">Bottom line</h2>
      {block.segments.length > 0 && block.status !== 'failed' && (
        <p className="font-reading text-lg leading-relaxed whitespace-pre-wrap">
          {block.segments.map((segment, i) => (
            <Fragment key={i}>
              {segment.text}
              {unique(segment.citations).map((citation) => (
                <button
                  key={citation.number}
                  type="button"
                  onClick={() => onCite(citation)}
                  aria-label={`Show study ${citation.number}`}
                  className="text-cite mx-0.5 cursor-pointer align-super font-sans text-xs font-semibold"
                >
                  [{citation.number}]
                </button>
              ))}
            </Fragment>
          ))}
        </p>
      )}
      {block.status === 'running' && <Waiting>{stageText(block, papers)}</Waiting>}
      {block.status === 'empty' && <p className="font-reading">{block.message}</p>}
      {block.status === 'done' && !block.supported && (
        <p className="text-warn mt-2 text-sm">No study is cited for this answer. Treat it with care.</p>
      )}
      {block.status === 'failed' && (
        <>
          <p className="text-fail">{block.message}</p>
          <RetryButton disabled={retryDisabled} onClick={onRetry} />
        </>
      )}
    </section>
  )
}

const unique = (citations: Citation[]) => [...new Map(citations.map((c) => [c.number, c])).values()]
