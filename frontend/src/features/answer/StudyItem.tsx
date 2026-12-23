import type { Study } from '../../api/types'
import { studyElementId } from './format'

type Props = { turnId: string; study: Study; quote: string | null }

export function StudyItem({ turnId, study, quote }: Props) {
  return (
    <li
      id={studyElementId(turnId, study.pmid)}
      className={`flex gap-3 rounded-md px-2 py-2 ${quote ? 'bg-cite/8' : ''}`}
    >
      <span className="text-cite w-6 shrink-0 text-sm font-semibold">{study.number ?? ''}</span>
      <div>
        <a
          href={`https://pubmed.ncbi.nlm.nih.gov/${study.pmid}/`}
          target="_blank"
          rel="noreferrer"
          className="font-medium underline-offset-2 hover:underline"
        >
          {study.title}
        </a>
        <p className="text-muted text-sm">
          {study.study_type}, {study.year ?? 'year unknown'}. {study.authors}, {study.journal}
        </p>
        {study.concern && (
          <p className="text-warn text-sm">The journal has published an expression of concern about this paper.</p>
        )}
        {quote && <blockquote className="border-cite font-reading mt-1 border-l-2 pl-3 text-sm">{quote}</blockquote>}
      </div>
    </li>
  )
}
