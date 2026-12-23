import { Component, type ReactNode } from 'react'
import { trackError } from '../lib/trackError'

/** Replaces a crashed page with a way out, and logs why. */
export class ErrorBoundary extends Component<{ children: ReactNode }, { crashed: boolean }> {
  state = { crashed: false }

  static getDerivedStateFromError() {
    return { crashed: true }
  }

  componentDidCatch(error: Error) {
    trackError(error, { place: 'page crash' })
  }

  render() {
    if (!this.state.crashed) return this.props.children
    return (
      <div role="alert" className="mx-auto max-w-xl px-4 py-16">
        <h1 className="text-xl font-semibold">This page stopped working</h1>
        <p className="text-muted mt-2">Your questions and answers are saved. Reload the page to continue.</p>
        <button
          type="button"
          onClick={() => window.location.reload()}
          className="bg-stain mt-4 rounded-md px-4 py-2 text-white"
        >
          Reload page
        </button>
      </div>
    )
  }
}
