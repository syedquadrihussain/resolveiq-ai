import { API_BASE } from './api'
import { useEffect, useState } from 'react'

type Incident = {
  id: number
  title: string
  description: string
  priority: string
  status: string
}

const API = API_BASE + '/incidents'

function IncidentManager() {
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState('low')
  const [message, setMessage] = useState('')

  useEffect(() => {
    fetch(API)
      .then((response) => {
        if (!response.ok) throw new Error()
        return response.json()
      })
      .then(setIncidents)
      .catch(() => setMessage('Could not load incidents'))
  }, [])

  async function addIncident() {
    try {
      const response = await fetch(API, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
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
