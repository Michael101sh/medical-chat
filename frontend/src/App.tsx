import { useState } from 'react'
import { ConnectionNotice } from './components/ConnectionNotice'
import { Header } from './components/Header'
import { ChatView } from './features/chat/ChatView'

export function App() {
  const [chatId] = useState(() => crypto.randomUUID())

  return (
    <div className="flex h-dvh flex-col">
      <Header />
      <ConnectionNotice />
      <main className="flex min-h-0 flex-1 flex-col">
        <ChatView key={chatId} chatId={chatId} />
      </main>
    </div>
  )
}
