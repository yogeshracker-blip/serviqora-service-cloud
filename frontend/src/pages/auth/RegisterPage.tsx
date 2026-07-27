import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { registerUser } from '@/api/auth'
import { useAppDispatch } from '@/hooks/useAppDispatch'
import { setSession } from '@/store/slices/authSlice'

const initialForm = {
  full_name: '',
  email: '',
  password: '',
  company_name: '',
  job_title: '',
}

export default function RegisterPage() {
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const [form, setForm] = useState(initialForm)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  function update(name: keyof typeof initialForm, value: string) {
    setForm((current) => ({ ...current, [name]: value }))
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      const session = await registerUser(form)
      dispatch(setSession(session))
      navigate('/', { replace: true })
    } catch (requestError: unknown) {
      const detail = (requestError as { response?: { data?: { detail?: string } } }).response?.data?.detail
      setError(detail ?? 'Workspace creation failed. Review the fields and try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <div className="mb-7">
        <p className="eyebrow">Start unified service operations</p>
        <h1 className="mt-2 text-2xl font-bold text-slate-950">Create your Serviqora workspace</h1>
        <p className="mt-2 text-sm text-slate-500">Your first account becomes the workspace owner.</p>
      </div>
      {error && <div className="error-banner">{error}</div>}
      <form onSubmit={submit} className="grid gap-4 sm:grid-cols-2">
        <div className="sm:col-span-2">
          <label className="label" htmlFor="company">Company or workspace</label>
          <input id="company" className="input" value={form.company_name} onChange={(event) => update('company_name', event.target.value)} required placeholder="Example Operations" />
        </div>
        <div>
          <label className="label" htmlFor="name">Full name</label>
          <input id="name" className="input" value={form.full_name} onChange={(event) => update('full_name', event.target.value)} required />
        </div>
        <div>
          <label className="label" htmlFor="title">Job title</label>
          <input id="title" className="input" value={form.job_title} onChange={(event) => update('job_title', event.target.value)} placeholder="Service Operations Lead" />
        </div>
        <div className="sm:col-span-2">
          <label className="label" htmlFor="email">Work email</label>
          <input id="email" className="input" type="email" value={form.email} onChange={(event) => update('email', event.target.value)} required />
        </div>
        <div className="sm:col-span-2">
          <label className="label" htmlFor="password">Password</label>
          <input id="password" className="input" type="password" minLength={10} value={form.password} onChange={(event) => update('password', event.target.value)} required placeholder="10+ chars with upper, lower, and number" />
        </div>
        <button className="btn-primary sm:col-span-2" disabled={loading}>{loading ? 'Creating workspace...' : 'Create workspace'}</button>
      </form>
      <p className="mt-6 text-center text-sm text-slate-500">Already have an account? <Link className="font-semibold text-primary-700" to="/login">Sign in</Link></p>
    </>
  )
}
