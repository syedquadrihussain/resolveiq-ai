import { useEffect, useState } from 'react'

function HealthStatus() {
  const [status, setStatus] = useState('Checking...')

  useEffect(() => {
    fetch('http://127.0.0.1:8000/health/db')
      .then((response) => setStatus(response.ok ? 'Connected' : 'Database unavailable'))
      .catch(() => setStatus('API not reachable'))
  }, [])

  return <p>System status: {status}</p>
}

export default HealthStatus
