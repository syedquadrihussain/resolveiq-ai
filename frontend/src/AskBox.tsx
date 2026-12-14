import { useState } from 'react'
import { API_BASE } from './api'
import type { Auth } from './auth'

function AskBox({ auth }: { auth: Auth | null }) {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)

  async function askQuestion() {
    if (!auth) return
    setLoading(true)
    setAnswer('')
    try {
      const response = await fetch(API_BASE + '/ask', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${auth.token}`,
        },
        body: JSON.stringify({ question }),
      })
      if (response.status === 401) {
        setAnswer('Your login expired. Please log in again.')
        return
      }
      if (response.status === 429) {
        setAnswer('Too many questions. Please try again later.')
        return
      }
      if (!response.ok) {
        setAnswer('Could not get an answer. Type at least 5 characters or try later.')
        return
      }
      const data = await response.json()
      setAnswer(data.answer)
    } catch {
      setAnswer('API not reachable')
    } finally {
      setLoading(false)
    }
  }

  if (!auth) {
    return (
      <section>
        <h2>Ask ResolveIQ</h2>
        <p>Please log in to use this.</p>
      </section>
    )
  }

  return (
    <section>
      <h2>Ask ResolveIQ</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault()
          askQuestion()
        }}
      >
        <input
          placeholder="Describe your IT problem"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Thinking...' : 'Ask'}
        </button>
      </form>
      <p style={{ whiteSpace: 'pre-wrap' }}>{answer}</p>
    </section>
  )
}

export default AskBox