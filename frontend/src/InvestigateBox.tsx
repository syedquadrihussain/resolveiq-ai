import { API_BASE } from './api'
import { useState } from 'react'
import type { Auth } from './auth'

type Result = { service: string; logs: string | null; resolution: string; sources: string[] }

function InvestigateBox({ auth }: { auth: Auth | null }) {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState<Result | null>(null)
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  async function investigate() {
    if (!auth) return
    setLoading(true)
    setResult(null)
    setMessage('')
    try {
      const response = await fetch(API_BASE + '/investigate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${auth.token}`,
        },
        body: JSON.stringify({ question }),
      })
      if (response.status === 401) {
        setMessage('Your login expired. Please log in again.')
        return
      }
      if (!response.ok) {
        setMessage('Could not investigate. Type at least 5 characters or try later.')
        return
      }
      setResult(await response.json())
    } catch {
      setMessage('API not reachable')
    } finally {
      setLoading(false)
    }
  }

  if (!auth) {
    return (
      <section>
        <h2>Investigate an incident</h2>
        <p>Please log in to use this.</p>
      </section>
    )
  }

  return (
    <section>
      <h2>Investigate an incident</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault()
          investigate()
        }}
      >
        <input
          placeholder="Example: Payment API shows error 500"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Investigating...' : 'Investigate'}
        </button>
      </form>
      <p>{message}</p>
      {result && (
        <div>
          <p>Service: {result.service}</p>
          <p style={{ whiteSpace: 'pre-wrap' }}>Logs (simulated): {result.logs ?? 'not checked'}</p>
          <p style={{ whiteSpace: 'pre-wrap' }}>{result.resolution}</p>
          <p>Documents searched: {result.sources.join(', ') || 'none'}</p>
        </div>
      )}
    </section>
  )
}

export default InvestigateBox
