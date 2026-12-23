import { ConnectionNotice } from './components/ConnectionNotice'
import { Header } from './components/Header'

export function App() {
  return (
    <div className="flex min-h-dvh flex-col">
      <Header />
      <ConnectionNotice />
      <main className="mx-auto w-full max-w-3xl flex-1 px-4 py-12">
        <h1 className="font-reading text-3xl">Ask a treatment question</h1>
        <p className="text-muted mt-3 max-w-prose">
          About glioblastoma, type 2 diabetes, heart failure or sepsis.
        </p>
      </main>
    </div>
  )
}
