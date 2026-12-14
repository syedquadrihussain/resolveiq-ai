import { API_BASE } from './api'
import { useEffect, useState } from 'react'

function HealthStatus() {
  const [status, setStatus] = useState('Checking...')

  useEffect(() => {
    fetch(API_BASE + '/health/db')
      .then((response) => setStatus(response.ok ? 'Connected' : 'Database unavailable'))
      .catch(() => setStatus('API not reachable'))
  }, [])

  return <p>System status: {status}</p>
}

export default HealthStatus
