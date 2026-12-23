import { useState } from 'react'
import type { Citation, RetryTarget, Turn } from '../../api/types'
import { useRetryTurn } from '../../api/useRetryTurn'
import { BottomLineBlock } from './BottomLineBlock'
import { studyElementId } from './format'
import { StudiesBlock } from './StudiesBlock'
import { TrialsBlock } from './TrialsBlock'

/** One answer: always the bottom line, then the studies, then the trials. */
export function AnswerView({ turn }: { turn: Turn }) {
  const [selected, setSelected] = useState<Citation | null>(null)
  const retry = useRetryTurn()
  // The server accepts a retry only when nothing is running for this answer
  const retryDisabled = turn.active || retry.isPending
  const again = (target: RetryTarget) => retry.mutate({ turnId: turn.id, target })

  function cite(citation: Citation) {
    setSelected(citation)
    document.getElementById(studyElementId(turn.id, citation.pmid))?.scrollIntoView?.({
      behavior: 'smooth',
      block: 'center',
    })
  }

  return (
    <div className="flex flex-col gap-4">
      <BottomLineBlock
        block={turn.bottom_line}
        papers={turn.studies.items.length}
        onCite={cite}
        onRetry={() => again('answer')}
        retryDisabled={retryDisabled}
      />
      <StudiesBlock turnId={turn.id} block={turn.studies} selected={selected} />
      <TrialsBlock block={turn.trials} onRetry={() => again('trials')} retryDisabled={retryDisabled} />
      {retry.isError && (
        <p role="alert" className="text-fail text-sm">
          {retry.error.message}
        </p>
      )}
    </div>
  )
}
