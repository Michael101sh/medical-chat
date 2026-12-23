// The shapes the backend returns. Keep in step with backend/app/models.

export type BlockStatus = 'running' | 'done' | 'empty' | 'failed'
export type Stage = 'understanding' | 'searching' | 'reading' | 'writing'
export type RetryTarget = 'answer' | 'trials'

export type Citation = { pmid: string; number: number; quote: string }
export type Segment = { text: string; citations: Citation[] }

export type BottomLine = {
  status: BlockStatus
  stage: Stage | null
  segments: Segment[]
  supported: boolean
  message: string | null
}

export type Study = {
  pmid: string
  title: string
  authors: string
  journal: string
  year: number | null
  study_type: string
  doi: string | null
  concern: boolean
  number: number | null
}

export type Studies = { status: BlockStatus; items: Study[]; message: string | null }

export type Trial = {
  nct_id: string
  title: string
  phases: string[]
  interventions: string[]
  countries: string[]
  enrollment: number | null
  start_date: string | null
  summary: string
  url: string
  reason: string | null
}

export type Trials = {
  status: BlockStatus
  items: Trial[]
  available: number
  ranked: boolean
  fetched_at: string | null
  stale: boolean
  attempt: number
  max_attempts: number
  message: string | null
}

export type Turn = {
  id: string
  chat_id: string
  question: string
  created_at: string
  active: boolean
  bottom_line: BottomLine
  studies: Studies
  trials: Trials
}

export type ChatSummary = {
  id: string
  title: string
  created_at: string
  updated_at: string
  active: boolean
}

export type Chat = { id: string; title: string; turns: Turn[] }

export type Health = { status: string; articles: number; claude_key_set: boolean }
