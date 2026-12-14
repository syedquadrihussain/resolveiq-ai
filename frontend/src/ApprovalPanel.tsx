import { API_BASE } from './api'
import { useCallback, useEffect, useState } from 'react'
import type { Auth } from './auth'

type Pending = { id: string; request: string; requested_by: string }

const API = API_BASE + '/actions'

function ApprovalPanel({ auth }: { auth: Auth | null }) {
  const [request, setRequest] = useState('')
  const [pending, setPending] = useState<Pending[]>([])
  const [message, setMessage] = useState('')

  const load = useCallback(async () => {
    if (!auth) {
      setPending([])
      return
    }
    try {
      const response = await fetch(API, { headers: { Authorization: `Bearer ${auth.token}` } })
      if (!response.ok) throw new Error()
      setPending(await response.json())
    } catch {
      setMessage('Could not load actions')
    }
  }, [auth])

  useEffect(() => {
    load()
  }, [load])

  async function createAction() {
    if (!auth) return
    try {
      const response = await fetch(API, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${auth.token}` },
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
    if (!auth) return
    try {
      const response = await fetch(`${API}/${id}/decision`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${auth.token}` },
        body: JSON.stringify({ decision }),
      })
      const data = await response.json()
      setMessage(response.ok ? data.result : (data.detail ?? 'Decision failed'))
      load()
    } catch {
      setMessage('API not reachable')
    }
  }

  if (!auth) {
    return (
      <section>
        <h2>Actions needing approval (simulated)</h2>
        <p>Please log in to use this.</p>
      </section>
    )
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
        {pending.map((item) => {
          const canDecide = auth.role === 'reviewer' && item.requested_by !== auth.username
          return (
            <li key={item.id}>
              {item.request} (requested by {item.requested_by}){' '}
              {canDecide ? (
                <>
                  <button onClick={() => decide(item.id, 'approve')}>Approve</button>{' '}
                  <button onClick={() => decide(item.id, 'reject')}>Reject</button>
                </>
              ) : (
                <em>waiting for another reviewer</em>
              )}
            </li>
          )
        })}
      </ul>
    </section>
  )
}

export default ApprovalPanel
