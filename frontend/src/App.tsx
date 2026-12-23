import { ConnectionNotice } from './components/ConnectionNotice'
import { Header } from './components/Header'
import { Workspace } from './features/tabs/Workspace'

export function App() {
  return (
    <div className="flex h-dvh flex-col">
      <Header />
      <ConnectionNotice />
      <Workspace />
    </div>
  )
}
