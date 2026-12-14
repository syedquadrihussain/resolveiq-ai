import { API_BASE } from './api'
import { useState } from 'react'
import type { Auth } from './auth'

type Props = {
  auth: Auth | null
  onLogin: (auth: Auth) => void
  onLogout: () => void
}

function LoginBox({ auth, onLogin, onLogout }: Props) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState('')

  async function login() {
    setMessage('')
    try {
      const response = await fetch(API_BASE + '/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ username, password }),
      })
      if (!response.ok) {
        setMessage('Wrong username or password')
        return
      }
      const data = await response.json()
      onLogin({ token: data.access_token, username: data.username, role: data.role })
      setPassword('')
    } catch {
      setMessage('API not reachable')
    }
  }

  if (auth) {
    return (
      <section>
        <p>
          Logged in as {auth.username} ({auth.role}){' '}
          <button onClick={onLogout}>Log out</button>
        </p>
      </section>
    )
  }

  return (
    <section>
      <h2>Log in</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault()
          login()
        }}
      >
        <input placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} />
        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <button type="submit">Log in</button>
      </form>
      <p>{message}</p>
    </section>
  )
}

export default LoginBox
