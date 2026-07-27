import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { getRequests } from '@/api/serviceCloud'
import Loading from '@/components/common/Loading'
import { PriorityBadge, StatusBadge } from '@/components/common/StatusBadge'
import { useAppSelector } from '@/hooks/useAppSelector'
import type { RequestStatus } from '@/types'

const statuses: Array<RequestStatus | 'ALL'> = [
  'ALL',
  'OPEN',
  'TRIAGED',
  'IN_PROGRESS',
  'WAITING_FOR_CUSTOMER',
  'WAITING_FOR_APPROVAL',
  'RESOLVED',
  'CLOSED',
]

export default function RequestsPage() {
  const [status, setStatus] = useState<RequestStatus | 'ALL'>('ALL')
  const role = useAppSelector((state) => state.auth.memberships[0]?.role)
  const isCustomer = role === 'CUSTOMER'
  const requests = useQuery({
    queryKey: ['requests', status],
    queryFn: () => getRequests(status === 'ALL' ? undefined : { status }),
  })

  if (requests.isLoading) return <Loading />

  return (
    <div className="space-y-6">
      <div className="page-heading">
        <div>
          <p className="eyebrow">Serviqora Request</p>
          <h1>{isCustomer ? 'My requests' : 'Agent queue'}</h1>
          <p>
            {isCustomer
              ? 'Track your requests, review service updates, and respond to the support team.'
              : 'Triage, assign, progress, and resolve service requests.'}
          </p>
        </div>
        <Link className="btn-primary" to="/portal">Create request</Link>
      </div>
      <div className="flex flex-wrap gap-2">
        {statuses.map((item) => (
          <button
            key={item}
            className={status === item ? 'filter-active' : 'filter'}
            onClick={() => setStatus(item)}
          >
            {item.replaceAll('_', ' ')}
          </button>
        ))}
      </div>
      <div className="card overflow-x-auto p-0">
        <table className="min-w-full divide-y divide-slate-200">
          <thead className="bg-slate-50">
            <tr>
              {['Key', 'Summary', 'Reporter', 'Status', 'Priority', 'Updated'].map((heading) => (
                <th key={heading}>{heading}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 bg-white">
            {requests.data?.map((request) => (
              <tr key={request.id}>
                <td>
                  <Link className="font-mono text-xs font-bold text-primary-700" to={`/requests/${request.id}`}>
                    {request.key}
                  </Link>
                </td>
                <td>
                  <Link className="font-semibold text-slate-900 hover:text-primary-700" to={`/requests/${request.id}`}>
                    {request.summary}
                  </Link>
                </td>
                <td>{request.reporter.full_name}</td>
                <td><StatusBadge status={request.status} /></td>
                <td><PriorityBadge priority={request.priority} /></td>
                <td>{new Date(request.updated_at).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {!requests.data?.length && (
          <div className="px-6 py-14 text-center text-sm text-slate-500">
            No requests match this filter.
          </div>
        )}
      </div>
    </div>
  )
}
