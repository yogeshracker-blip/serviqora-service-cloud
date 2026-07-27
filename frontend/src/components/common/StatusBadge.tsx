import type { RequestPriority, RequestStatus } from '@/types'

const statusStyles: Record<RequestStatus, string> = {
  OPEN: 'bg-blue-50 text-blue-700 ring-blue-600/20',
  TRIAGED: 'bg-violet-50 text-violet-700 ring-violet-600/20',
  IN_PROGRESS: 'bg-amber-50 text-amber-800 ring-amber-600/20',
  WAITING_FOR_CUSTOMER: 'bg-cyan-50 text-cyan-800 ring-cyan-600/20',
  WAITING_FOR_APPROVAL: 'bg-fuchsia-50 text-fuchsia-800 ring-fuchsia-600/20',
  RESOLVED: 'bg-emerald-50 text-emerald-700 ring-emerald-600/20',
  CLOSED: 'bg-slate-100 text-slate-700 ring-slate-500/20',
  CANCELLED: 'bg-red-50 text-red-700 ring-red-600/20',
}

const priorityStyles: Record<RequestPriority, string> = {
  CRITICAL: 'text-red-700 bg-red-50',
  HIGH: 'text-orange-700 bg-orange-50',
  MEDIUM: 'text-blue-700 bg-blue-50',
  LOW: 'text-slate-600 bg-slate-100',
}

export function StatusBadge({ status }: { status: RequestStatus }) {
  return <span className={`badge ring-1 ring-inset ${statusStyles[status]}`}>{status.replaceAll('_', ' ')}</span>
}

export function PriorityBadge({ priority }: { priority: RequestPriority }) {
  return <span className={`badge ${priorityStyles[priority]}`}>{priority}</span>
}
