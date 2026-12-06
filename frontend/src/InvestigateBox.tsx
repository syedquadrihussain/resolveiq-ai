import { useState } from 'react'

type Result = { service: string; logs: string | null; resolution: string; sources: string[] }

function InvestigateBox() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState<Result | null>(null)
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  async function investigate() {
    setLoading(true)
    setResult(null)
    setMessage('')
    try {
      const response = await fetch('http://127.0.0.1:8000/investigate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question }),
      })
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

