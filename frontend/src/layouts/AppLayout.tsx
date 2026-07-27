import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import apiClient from '@/api/client'
import Brand from '@/components/common/Brand'
import { useAppDispatch } from '@/hooks/useAppDispatch'
import { useAppSelector } from '@/hooks/useAppSelector'
import { clearCredentials } from '@/store/slices/authSlice'
import type { OrganizationRole } from '@/types'

interface NavigationItem {
  to: string
  label: string
  mark: string
  roles?: OrganizationRole[]
}

const navigation: NavigationItem[] = [
  { to: '/', label: 'Overview', mark: 'O' },
  { to: '/portal', label: 'Service portal', mark: '+' },
  { to: '/requests', label: 'Requests', mark: 'Q' },
  {
    to: '/service-projects',
    label: 'Service projects',
    mark: 'P',
    roles: ['OWNER', 'ADMIN', 'AGENT'],
  },
  { to: '/modules', label: 'Platform modules', mark: 'M' },
  {
    to: '/settings/people',
    label: 'People and roles',
    mark: 'U',
    roles: ['OWNER', 'ADMIN'],
  },
]

export default function AppLayout() {
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const { user, memberships } = useAppSelector((state) => state.auth)
  const workspace = memberships[0]
  const role = workspace?.role
  const links = navigation
    .filter((item) => !item.roles || (role && item.roles.includes(role)))
    .map((item) => ({
      ...item,
      label: item.to === '/requests' && role === 'CUSTOMER' ? 'My requests' : item.label,
    }))

  async function logout() {
    try {
      await apiClient.post('/api/v1/auth/logout')
    } catch {
      // Browser-side credential cleanup still completes when the API is unavailable.
    }
    dispatch(clearCredentials())
    navigate('/login', { replace: true })
  }

  return (
    <div className="min-h-screen bg-slate-100 lg:flex">
      <aside className="border-b border-slate-800 bg-slate-950 text-white lg:fixed lg:inset-y-0 lg:w-64 lg:border-b-0 lg:border-r">
        <div className="flex h-20 items-center justify-between px-5 lg:px-6">
          <Brand inverse />
          <span className="badge bg-cyan-400/10 text-cyan-300">v2</span>
        </div>
        <nav className="flex gap-2 overflow-x-auto px-4 pb-4 lg:block lg:space-y-1 lg:overflow-visible lg:pb-0">
          {links.map(({ to, label, mark }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) => `nav-link ${isActive ? 'nav-link-active' : ''}`}
            >
              <span className="grid h-7 w-7 shrink-0 place-items-center rounded-lg bg-white/5 text-xs font-bold">
                {mark}
              </span>
              <span className="whitespace-nowrap">{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="hidden border-t border-slate-800 p-5 lg:absolute lg:bottom-0 lg:left-0 lg:right-0 lg:block">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">Workspace</p>
          <p className="mt-2 truncate text-sm font-semibold">{workspace?.organization.name}</p>
          <p className="mt-1 text-xs text-cyan-300">{workspace?.role}</p>
        </div>
      </aside>
      <div className="min-w-0 flex-1 lg:pl-64">
        <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-200 bg-white/90 px-5 backdrop-blur md:px-8">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-400">
              Serviqora Service Cloud
            </p>
            <p className="mt-1 text-sm font-medium text-slate-700">
              Service operations, intelligently unified.
            </p>
          </div>
          <div className="flex items-center gap-3">
            <div className="hidden text-right sm:block">
              <p className="text-sm font-semibold text-slate-900">{user?.full_name}</p>
              <p className="text-xs text-slate-400">{user?.job_title || user?.email}</p>
            </div>
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-primary-100 font-bold text-primary-700">
              {user?.full_name.charAt(0).toUpperCase()}
            </div>
            <button className="btn-secondary px-3" onClick={logout}>Sign out</button>
          </div>
        </header>
        <main className="p-5 md:p-8"><Outlet /></main>
      </div>
    </div>
  )
}
