import type { Citation, Studies, Study } from '../../api/types'
import { StudyItem } from './StudyItem'
import { Waiting } from './Waiting'

type Props = { turnId: string; block: Studies; selected: Citation | null }

export function StudiesBlock({ turnId, block, selected }: Props) {
  const cited = block.items.filter((study) => study.number !== null)
  const others = block.items.filter((study) => study.number === null)
  const list = (studies: Study[]) => (
    <ol className="divide-line divide-y">
      {studies.map((study) => (
        <StudyItem
          key={study.pmid}
          turnId={turnId}
          study={study}
          quote={selected?.pmid === study.pmid ? selected.quote : null}
        />
      ))}
    </ol>
  )

  return (
    <section aria-label="Studies">
      <h2 className="mb-1 font-semibold">Studies</h2>
      {block.status === 'running' && block.items.length === 0 && <Waiting>Looking for papers</Waiting>}
      {block.status === 'empty' && <p className="text-muted text-sm">No studies to show.</p>}
      {block.status === 'failed' && <p className="text-fail text-sm">{block.message}</p>}
      {block.status === 'done' && cited.length === 0 && others.length > 0 && (
        <p className="text-muted text-sm">Reviewed, not cited</p>
      )}
      {cited.length === 0 ? list(others) : list(cited)}
      {cited.length > 0 && others.length > 0 && (
        <details className="mt-1">
          <summary className="text-muted cursor-pointer text-sm">Also reviewed ({others.length})</summary>
          {list(others)}
        </details>
      )}
    </section>
  )
}
