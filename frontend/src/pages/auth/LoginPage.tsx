import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { loginUser } from '@/api/auth'
import { useAppDispatch } from '@/hooks/useAppDispatch'
import { setSession } from '@/store/slices/authSlice'

export default function LoginPage() {
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function submit(event: React.FormEvent) {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      const session = await loginUser({ email, password })
      dispatch(setSession(session))
      navigate('/', { replace: true })
    } catch {
      setError('The email or password is incorrect.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <div className="mb-7">
        <p className="eyebrow">Welcome back</p>
        <h1 className="mt-2 text-2xl font-bold text-slate-950">Sign in to your service workspace</h1>
        <p className="mt-2 text-sm text-slate-500">Coordinate requests, incidents, changes, and operations from one platform.</p>
      </div>
      {error && <div className="error-banner">{error}</div>}
      <form onSubmit={submit} className="space-y-5">
        <div>
          <label className="label" htmlFor="email">Work email</label>
          <input id="email" className="input" type="email" value={email} onChange={(event) => setEmail(event.target.value)} required placeholder="you@company.com" />
        </div>
        <div>
          <label className="label" htmlFor="password">Password</label>
          <input id="password" className="input" type="password" value={password} onChange={(event) => setPassword(event.target.value)} required placeholder="Your password" />
        </div>
        <button className="btn-primary w-full" disabled={loading}>{loading ? 'Signing in...' : 'Sign in'}</button>
      </form>
      <p className="mt-6 text-center text-sm text-slate-500">New to Serviqora? <Link className="font-semibold text-primary-700 hover:text-primary-800" to="/register">Create a workspace</Link></p>
    </>
  )
}
