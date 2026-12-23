import type { BottomLine } from '../../api/types'

export function stageText({ stage }: BottomLine, papers: number): string {
  if (stage === 'searching') return 'Searching 10,000 papers'
  if (stage === 'reading') return `Reading ${papers} ${papers === 1 ? 'paper' : 'papers'}`
  if (stage === 'writing') return 'Writing the bottom line'
  return 'Reading your question'
}

export const formatDate = (iso: string) =>
  new Date(iso).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' })

export const studyElementId = (turnId: string, pmid: string) => `study-${turnId}-${pmid}`
