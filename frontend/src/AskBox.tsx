import { useState } from 'react'

function AskBox() {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)

  async function askQuestion() {
    setLoading(true)
    setAnswer('')
    try {
      const response = await fetch('http://127.0.0.1:8000/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question }),
      })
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
