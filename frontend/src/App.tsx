import { useEffect, useState } from 'react'

type Health = { status: string; articles: number; claude_key_set: boolean }

// Placeholder that proves the frontend can reach the backend. Replace it.
function App() {
  const [health, setHealth] = useState<Health | null>(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    fetch('/api/health')
      .then((response) => response.json())
      .then(setHealth)
      .catch(() => setFailed(true))
  }, [])

  return (
    <main>
      <h1>Medint FS assessment</h1>
      {failed && <p>Backend is not reachable. Start it on port 8000.</p>}
      {health && (
        <p>
          Backend connected: {health.articles.toLocaleString()} articles, Claude key{' '}
          {health.claude_key_set ? 'set' : 'missing'}.
        </p>
      )}
    </main>
  )
}

export default App
