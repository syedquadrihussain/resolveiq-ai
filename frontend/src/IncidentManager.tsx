import { API_BASE } from './api'
import { useEffect, useState } from 'react'
import type { Auth } from './auth'

type Incident = {
  id: number
  title: string
  description: string
  priority: string
  status: string
}

const API = API_BASE + '/incidents'

function IncidentManager({ auth }: { auth: Auth | null }) {
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState('low')
  const [message, setMessage] = useState('')

  useEffect(() => {
    if (!auth) return
    fetch(API, { headers: { Authorization: `Bearer ${auth.token}` } })
      .then((response) => {
        if (!response.ok) throw new Error()
        return response.json()
      })
      .then(setIncidents)
      .catch(() => setMessage('Could not load incidents'))
  }, [auth])

  async function addIncident() {
    if (!auth) return
    try {
      const response = await fetch(API, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${auth.token}`,
        },
        body: JSON.stringify({ title, description, priority }),
      })
      if (!response.ok) {
        setMessage('Not saved. Title needs 3+ letters, description 5+.')
        return
      }
      const created: Incident = await response.json()
      setIncidents((list) => [created, ...list])
      setTitle('')
      setDescription('')
      setMessage('Incident saved')
    } catch {
      setMessage('API not reachable')
    }
  }

  if (!auth) {
    return (
      <section>
        <h2>Incidents</h2>
        <p>Please log in to see and add incidents.</p>
      </section>
    )
  }

  return (
    <section>
      <h2>New Incident</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault()
          addIncident()
        }}
      >
        <input placeholder="Title" value={title} onChange={(e) => setTitle(e.target.value)} />
        <input placeholder="Description" value={description} onChange={(e) => setDescription(e.target.value)} />
        <select value={priority} onChange={(e) => setPriority(e.target.value)}>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
        <button type="submit">Add</button>
      </form>
      <p>{message}</p>

      <h2>Incidents</h2>
      <ul>
        {incidents.map((item) => (
          <li key={item.id}>
            #{item.id} {item.title}: {item.description} ({item.priority}, {item.status})
          </li>
        ))}
      </ul>
    </section>
  )
}

export default IncidentManager
