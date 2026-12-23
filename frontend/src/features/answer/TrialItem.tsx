import type { Trial } from '../../api/types'

export function TrialItem({ trial }: { trial: Trial }) {
  const facts = [
    // "NA" means the trial has no phase
    trial.phases.filter((phase) => phase !== 'NA').join(', ').replaceAll('PHASE', 'Phase '),
    trial.enrollment ? `${trial.enrollment} patients` : '',
    trial.countries.join(', '),
  ].filter(Boolean)

  return (
    <li className="py-2">
      <a href={trial.url} target="_blank" rel="noreferrer" className="font-medium underline-offset-2 hover:underline">
        {trial.title}
      </a>
      {trial.reason && <p className="text-sm">{trial.reason}</p>}
      <p className="text-muted text-sm">{[trial.nct_id, ...facts].join('. ')}</p>
    </li>
  )
}
