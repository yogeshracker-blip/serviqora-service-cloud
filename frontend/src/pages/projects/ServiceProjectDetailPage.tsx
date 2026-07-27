import { useQuery } from '@tanstack/react-query'
import { Link, useParams } from 'react-router-dom'
import { getProject, getRequests, getRequestTypes } from '@/api/serviceCloud'
import Loading from '@/components/common/Loading'
import { PriorityBadge, StatusBadge } from '@/components/common/StatusBadge'

export default function ServiceProjectDetailPage() {
  const { projectId = '' } = useParams()
  const project = useQuery({ queryKey: ['project', projectId], queryFn: () => getProject(projectId), enabled: Boolean(projectId) })
  const requestTypes = useQuery({ queryKey: ['request-types', projectId], queryFn: () => getRequestTypes(projectId), enabled: Boolean(projectId) })
  const requests = useQuery({ queryKey: ['requests', projectId], queryFn: () => getRequests({ project_id: projectId }), enabled: Boolean(projectId) })
  if (project.isLoading || requestTypes.isLoading || requests.isLoading) return <Loading />
  if (!project.data) return <div className="error-banner">Service project could not be loaded.</div>

  return (
    <div className="space-y-7">
      <div className="page-heading">
        <div><p className="eyebrow">{project.data.key} / {project.data.template.replaceAll('_', ' ')}</p><h1>{project.data.name}</h1><p>{project.data.description || 'Service portal and agent operations.'}</p></div>
        <Link className="btn-primary" to={`/portal?project=${projectId}`}>Open portal</Link>
      </div>

      <section className="grid gap-4 md:grid-cols-3">
        {requestTypes.data?.map((type) => (
          <div className="card" key={type.id}>
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-cyan-50 text-lg">{type.icon === 'incident' ? '!' : type.icon === 'question' ? '?' : '+'}</div>
            <h2 className="mt-4 font-semibold text-slate-950">{type.name}</h2>
            <p className="mt-2 text-sm leading-5 text-slate-500">{type.description}</p>
          </div>
        ))}
      </section>

      <section className="card overflow-hidden p-0">
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-5"><div><p className="eyebrow">Queue</p><h2 className="mt-1 text-lg font-semibold">Project requests</h2></div><span className="badge bg-slate-100 text-slate-700">{requests.data?.length ?? 0} total</span></div>
        <div className="divide-y divide-slate-100">
          {requests.data?.map((request) => (
            <Link key={request.id} to={`/requests/${request.id}`} className="grid gap-3 px-6 py-4 hover:bg-slate-50 md:grid-cols-[90px_1fr_160px_100px] md:items-center">
              <span className="font-mono text-xs font-bold text-primary-700">{request.key}</span>
              <span className="text-sm font-semibold text-slate-900">{request.summary}</span>
              <StatusBadge status={request.status} />
              <PriorityBadge priority={request.priority} />
            </Link>
          ))}
          {!requests.data?.length && <div className="px-6 py-12 text-center text-sm text-slate-500">No requests have been submitted to this project.</div>}
        </div>
      </section>
    </div>
  )
}
