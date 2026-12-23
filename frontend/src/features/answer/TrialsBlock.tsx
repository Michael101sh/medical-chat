import type { Trials } from '../../api/types'
import { formatDate } from './format'
import { RetryButton } from './RetryButton'
import { TrialItem } from './TrialItem'
import { Waiting } from './Waiting'

type Props = { block: Trials; onRetry: () => void; retryDisabled: boolean }

export function TrialsBlock({ block, onRetry, retryDisabled }: Props) {
  return (
    <section aria-label="Clinical trials" className="border-line rounded-lg border border-dashed px-4 py-3">
      <h2 className="font-semibold">Clinical trials recruiting now</h2>
      {block.status === 'running' && (
        <Waiting>
          {block.attempt > 1
            ? `The trials registry is slow. Attempt ${block.attempt} of ${block.max_attempts}`
            : 'Checking the trials registry'}
        </Waiting>
      )}
      {block.status === 'failed' && <p className="text-fail text-sm">{block.message}</p>}
      {block.status === 'empty' && (
        <p className="text-muted text-sm">
          {block.available > 0
            ? `None of the ${block.available} recruiting trials match this question.`
            : 'No recruiting trials to show.'}
        </p>
      )}
      {block.stale && block.fetched_at && (
        <p className="text-warn text-sm">
          The registry did not respond. This list is from {formatDate(block.fetched_at)}.
        </p>
      )}
      {block.items.length > 0 && (
        <>
          {!block.ranked && <p className="text-warn text-sm">These trials are not sorted for your question.</p>}
          <ul className="divide-line divide-y">
            {block.items.map((trial) => (
              <TrialItem key={trial.nct_id} trial={trial} />
            ))}
          </ul>
        </>
      )}
      {block.fetched_at && !block.stale && <p className="text-muted text-sm">Checked {formatDate(block.fetched_at)}</p>}
      {block.status !== 'running' && (
        <RetryButton
          label={block.status === 'failed' ? 'Try again' : 'Refresh trials'}
          disabled={retryDisabled}
          onClick={onRetry}
        />
      )}
    </section>
  )
}
