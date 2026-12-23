import { Route, Routes } from 'react-router'
import { ConnectionNotice } from './components/ConnectionNotice'
import { Header } from './components/Header'
import { Workspace } from './features/tabs/Workspace'

export function App() {
  return (
    <div className="flex h-dvh flex-col">
      <Header />
      <ConnectionNotice />
      <Routes>
        <Route path="/chat/:chatId" element={<Workspace />} />
        <Route path="*" element={<Workspace />} />
      </Routes>
    </div>
  )
}
