import { useHealth } from '../api/useHealth'

/** Says when the backend cannot be used. Loaded answers stay on screen under it. */
export function ConnectionNotice() {
  const { data, isError } = useHealth()
  const message = isError
    ? 'Cannot reach the server. Trying again.'
    : data && !data.claude_key_set
      ? 'The Claude API key is missing. Add it to .env and restart the backend.'
      : null

  // The region is always there, so screen readers announce a message when it appears
  return (
    <div role="status">
      {message && <p className="bg-warn-ground text-warn px-4 py-2 text-sm">{message}</p>}
    </div>
  )
}
