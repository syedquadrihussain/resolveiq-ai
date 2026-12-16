import { useState } from 'react'
import ApprovalPanel from './ApprovalPanel'
import AskBox from './AskBox'
import Header from './Header'
import HealthStatus from './HealthStatus'
import IncidentManager from './IncidentManager'
import InvestigateBox from './InvestigateBox'
import LoginBox from './LoginBox'
import type { Auth } from './auth'

function App() {
  const [auth, setAuth] = useState<Auth | null>(null)

  return (
    <main>
      <Header />
      <HealthStatus />
      <LoginBox auth={auth} onLogin={setAuth} onLogout={() => setAuth(null)} />
      <AskBox auth={auth} />
      <InvestigateBox auth={auth} />
      <IncidentManager auth={auth} />
      <ApprovalPanel auth={auth} />
    </main>
  )
}

export default App
