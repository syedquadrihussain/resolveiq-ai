import { useEffect, useState } from 'react'

type Pending = { id: string; request: string }

const API = 'http://127.0.0.1:8000/actions'

function ApprovalPanel() {
  const [request, setRequest] = useState('')
  const [pending, setPending] = useState<Pending[]>([])
  const [message, setMessage] = useState('')

  async function load() {
    try {
      const response = await fetch(API)
      if (!response.ok) throw new Error()
      setPending(await response.json())
    } catch {
      setMessage('Could not load actions')
    }
  }

  useEffect(() => {
    load()
  }, [])

  async function createAction() {
    try {
      const response = await fetch(API, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ request }),
      })
      if (!response.ok) {
        setMessage('Not created. Type at least 5 characters.')
        return
      }
      setRequest('')
      setMessage('Waiting for approval')
      load()
    } catch {
      setMessage('API not reachable')
    }
  }

  async function decide(id: string, decision: 'approve' | 'reject') {
    try {
      const response = await fetch(`${API}/${id}/decision`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ decision }),
      })
      const data = await response.json()
      setMessage(response.ok ? data.result : 'Decision failed')
      load()
    } catch {
      setMessage('API not reachable')
    }
  }

  return (
    <section>
      <h2>Actions needing approval (simulated)</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault()
          createAction()
        }}
      >
        <input
          placeholder="Example: Unlock account for user ravi"
          value={request}
          onChange={(e) => setRequest(e.target.value)}
        />
        <button type="submit">Request</button>
      </form>
      <p>{message}</p>
      <ul>
        {pending.map((item) => (
          <li key={item.id}>
            {item.request}{' '}
            <button onClick={() => decide(item.id, 'approve')}>Approve</button>{' '}
            <button onClick={() => decide(item.id, 'reject')}>Reject</button>
          </li>
        ))}
      </ul>
    </section>
  )
}

export default ApprovalPanel
