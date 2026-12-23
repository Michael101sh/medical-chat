import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import type { Study, Turn } from '../../api/types'
import { fakeFetch, makeTurn, withQueryClient } from '../../test/fixtures'
import { AnswerView } from './AnswerView'

const study = (pmid: string, number: number | null): Study => ({
  pmid,
  title: `Paper ${pmid}`,
  authors: 'Stupp R et al.',
  journal: 'NEJM',
  year: 2005,
  study_type: 'Randomized trial',
  doi: null,
  concern: false,
  number,
})

const show = (turn: Turn) => render(<AnswerView turn={turn} />, { wrapper: withQueryClient() })

const answered = makeTurn({
  bottom_line: {
    status: 'done',
    stage: null,
    supported: true,
    message: null,
    segments: [{ text: 'It helps.', citations: [{ pmid: '1', number: 1, quote: 'Survival improved.' }] }],
  },
  studies: { status: 'done', message: null, items: [study('1', 1), study('2', null)] },
})

describe('AnswerView', () => {
  it('shows the three blocks in order', () => {
    show(answered)
    const names = screen.getAllByRole('region').map((r) => r.getAttribute('aria-label'))
    expect(names).toEqual(['Bottom line', 'Studies', 'Clinical trials'])
  })

  it('shows the quoted passage when a citation is chosen', async () => {
    show(answered)
    expect(screen.queryByText('Survival improved.')).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: 'Show study 1' }))
    expect(within(screen.getByRole('region', { name: 'Studies' })).getByText('Survival improved.')).toBeTruthy()
    expect(screen.getByText('Also reviewed (1)')).toBeTruthy()
  })

  it('shows the stage and the trials attempt while working', () => {
    show(
      makeTurn({
        active: true,
        bottom_line: { status: 'running', stage: 'searching', segments: [], supported: false, message: null },
        studies: { status: 'running', items: [], message: null },
        trials: { ...makeTurn().trials, status: 'running', attempt: 2 },
      }),
    )
    expect(screen.getByText('Searching 10,000 papers')).toBeTruthy()
    expect(screen.getByText('The trials registry is slow. Attempt 2 of 4')).toBeTruthy()
  })

  it('retries only the trials when they fail', async () => {
    const fetch = fakeFetch([202, makeTurn({ active: true })])
    show(makeTurn({ trials: { ...makeTurn().trials, status: 'failed', message: 'Not responding.' } }))

    await userEvent.click(screen.getByRole('button', { name: 'Try again' }))

    expect(fetch.mock.calls[0][1]?.body).toBe(JSON.stringify({ target: 'trials' }))
  })

  it('keeps the papers in view when nothing cites them', () => {
    show(makeTurn({ studies: { status: 'done', message: null, items: [study('1', null)] } }))
    expect(screen.getByText('Paper 1')).toBeTruthy()
    expect(screen.queryByText(/Also reviewed/)).toBeNull()
    expect(screen.getByText('Reviewed, not cited')).toBeTruthy()
  })

  it('explains an empty answer', () => {
    show(
      makeTurn({
        bottom_line: { status: 'empty', stage: null, segments: [], supported: false, message: 'Not covered.' },
        studies: { status: 'empty', items: [], message: null },
        trials: { ...makeTurn().trials, status: 'empty', available: 30 },
      }),
    )
    expect(screen.getByText('Not covered.')).toBeTruthy()
    expect(screen.getByText('No studies to show.')).toBeTruthy()
    expect(screen.getByText('None of the 30 recruiting trials match this question.')).toBeTruthy()
  })

  it('retries a failed bottom line and keeps the papers', async () => {
    const fetch = fakeFetch([202, makeTurn({ active: true })])
    show(
      makeTurn({
        bottom_line: { status: 'failed', stage: null, segments: [], supported: false, message: 'Claude is busy.' },
        studies: { status: 'done', message: null, items: [study('1', null)] },
      }),
    )
    expect(screen.getByText('Paper 1')).toBeTruthy()

    await userEvent.click(screen.getByRole('button', { name: 'Try again' }))

    expect(fetch.mock.calls[0][1]?.body).toBe(JSON.stringify({ target: 'answer' }))
  })

  it('warns about an old list and about an answer with no citations', () => {
    show(makeTurn({ trials: { ...makeTurn().trials, stale: true, fetched_at: '2026-01-01T00:00:00Z' } }))
    expect(screen.getByText(/This list is from/)).toBeTruthy()
    expect(screen.getByText(/No study is cited/)).toBeTruthy()
  })
})
