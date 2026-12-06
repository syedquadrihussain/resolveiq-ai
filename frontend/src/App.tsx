import ApprovalPanel from './ApprovalPanel'
import AskBox from './AskBox'
import Header from './Header'
import HealthStatus from './HealthStatus'
import IncidentManager from './IncidentManager'

function App() {
  return (
    <main>
      <Header />
      <HealthStatus />
      <AskBox />
      <IncidentManager />
      <ApprovalPanel />
    </main>
  )
}

export default App


