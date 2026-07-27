import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { getDashboardSummary, getRequests } from '@/api/serviceCloud'
import Loading from '@/components/common/Loading'
import { PriorityBadge, StatusBadge } from '@/components/common/StatusBadge'
import { useAppSelector } from '@/hooks/useAppSelector'

const cards = [
  ['Open', 'open_requests', 'Needs triage or assignment'],
  ['In progress', 'in_progress_requests', 'Actively being worked'],
  ['Waiting', 'waiting_requests', 'Customer or approval dependency'],
  ['Resolved', 'resolved_requests', 'Resolved or closed'],
  ['Unassigned', 'unassigned_requests', 'Requires an owner'],
] as const

export default function DashboardPage() {
  const role = useAppSelector((state) => state.auth.memberships[0]?.role)
  const canConfigure = role === 'OWNER' || role === 'ADMIN'
  const summary = useQuery({ queryKey: ['dashboard'], queryFn: getDashboardSummary })
  const requests = useQuery({ queryKey: ['requests', 'recent'], queryFn: () => getRequests() })
  if (summary.isLoading || requests.isLoading) return <Loading />

  return (
    <div className="space-y-8">
      <section className="hero-panel">
        <div>
          <p className="eyebrow text-cyan-200">Serviqora Service Cloud</p>
          <h1 className="mt-3 max-w-3xl text-3xl font-bold tracking-tight text-white md:text-4xl">Service operations, intelligently unified.</h1>
          <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-300">One operating layer for IT service management, employee support, customer operations, cloud operations, security operations, and AI-assisted workflows.</p>
        </div>
        <div className="mt-6 flex flex-wrap gap-3">
          <Link className="btn-light" to="/portal">Raise a request</Link>
          {canConfigure && <Link className="btn-ghost-light" to="/service-projects">Configure services</Link>}
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
        {cards.map(([label, key, description]) => (
          <div className="metric-card" key={key}>
            <p className="text-sm font-medium text-slate-500">{label}</p>
            <p className="mt-3 text-3xl font-bold text-slate-950">{summary.data?.[key] ?? 0}</p>
            <p className="mt-2 text-xs leading-5 text-slate-400">{description}</p>
          </div>
        ))}
      </section>

      <section className="card overflow-hidden p-0">
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-5">
          <div><p className="eyebrow">Request activity</p><h2 className="mt-1 text-lg font-semibold text-slate-950">Recent requests</h2></div>
          <Link className="text-sm font-semibold text-primary-700" to="/requests">View all</Link>
        </div>
        <div className="divide-y divide-slate-100">
          {(requests.data ?? []).slice(0, 6).map((request) => (
            <Link key={request.id} to={`/requests/${request.id}`} className="grid gap-3 px-6 py-4 transition hover:bg-slate-50 md:grid-cols-[100px_1fr_150px_110px] md:items-center">
              <span className="font-mono text-xs font-semibold text-primary-700">{request.key}</span>
              <div><p className="text-sm font-semibold text-slate-900">{request.summary}</p><p className="mt-1 text-xs text-slate-500">Reported by {request.reporter.full_name}</p></div>
              <StatusBadge status={request.status} />
              <PriorityBadge priority={request.priority} />
            </Link>
          ))}
          {!requests.data?.length && <div className="px-6 py-12 text-center text-sm text-slate-500">No service requests yet. Open the portal to submit the first one.</div>}
        </div>
      </section>
    </div>
  )
}
