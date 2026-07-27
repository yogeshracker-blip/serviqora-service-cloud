import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link, useParams } from 'react-router-dom'
import { addComment, getRequest, transitionRequest } from '@/api/serviceCloud'
import Loading from '@/components/common/Loading'
import { PriorityBadge, StatusBadge } from '@/components/common/StatusBadge'
import { useAppSelector } from '@/hooks/useAppSelector'
import type { RequestStatus } from '@/types'

const staffTransitions: RequestStatus[] = [
  'OPEN',
  'TRIAGED',
  'IN_PROGRESS',
  'WAITING_FOR_CUSTOMER',
  'WAITING_FOR_APPROVAL',
  'RESOLVED',
  'CLOSED',
  'CANCELLED',
]

function customerTransitions(status: RequestStatus): RequestStatus[] {
  if (status === 'RESOLVED') return ['CLOSED', 'OPEN']
  if (status === 'OPEN' || status === 'TRIAGED') return ['CANCELLED']
  return []
}

export default function RequestDetailPage() {
  const { requestId = '' } = useParams()
  const queryClient = useQueryClient()
  const role = useAppSelector((state) => state.auth.memberships[0]?.role)
  const isCustomer = role === 'CUSTOMER'
  const [comment, setComment] = useState('')
  const [internal, setInternal] = useState(false)
  const request = useQuery({
    queryKey: ['request', requestId],
    queryFn: () => getRequest(requestId),
    enabled: Boolean(requestId),
  })
  const transition = useMutation({
    mutationFn: (status: RequestStatus) => transitionRequest(requestId, status),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['request', requestId] }),
  })
  const commentMutation = useMutation({
    mutationFn: () => addComment(requestId, comment, isCustomer ? false : internal),
    onSuccess: async () => {
      setComment('')
      await queryClient.invalidateQueries({ queryKey: ['request', requestId] })
    },
  })

  if (request.isLoading) return <Loading />
  if (!request.data) return <div className="error-banner">Request could not be loaded.</div>

  const item = request.data
  const availableTransitions = (isCustomer ? customerTransitions(item.status) : staffTransitions)
    .filter((status) => status !== item.status)

  return (
    <div className="space-y-6">
      <div>
        <Link className="text-sm font-semibold text-primary-700" to="/requests">
          &lt;- {isCustomer ? 'My requests' : 'Agent queue'}
        </Link>
        <div className="mt-4 flex flex-wrap items-center gap-3">
          <span className="font-mono text-sm font-bold text-primary-700">{item.key}</span>
          <StatusBadge status={item.status} />
          <PriorityBadge priority={item.priority} />
        </div>
        <h1 className="mt-3 text-3xl font-bold tracking-tight text-slate-950">{item.summary}</h1>
      </div>
      <div className="grid gap-6 xl:grid-cols-[1fr_330px]">
        <main className="space-y-6">
          <section className="card">
            <p className="eyebrow">Description</p>
            <p className="mt-4 whitespace-pre-wrap text-sm leading-7 text-slate-700">
              {item.description || 'No description provided.'}
            </p>
          </section>
          <section className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="eyebrow">Conversation</p>
                <h2 className="mt-1 text-lg font-semibold">
                  {isCustomer ? 'Service updates and replies' : 'Comments and internal notes'}
                </h2>
              </div>
              <span className="text-xs text-slate-400">{item.comments.length} entries</span>
            </div>
            <div className="mt-5 space-y-4">
              {item.comments.map((entry) => (
                <div
                  key={entry.id}
                  className={`rounded-xl border p-4 ${
                    entry.is_internal ? 'border-amber-200 bg-amber-50' : 'border-slate-200 bg-slate-50'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-semibold text-slate-900">{entry.author.full_name}</p>
                    <span className="text-xs text-slate-400">
                      {entry.is_internal ? 'Internal note' : 'Public reply'} ·{' '}
                      {new Date(entry.created_at).toLocaleString()}
                    </span>
                  </div>
                  <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-slate-700">{entry.body}</p>
                </div>
              ))}
              {!item.comments.length && <p className="text-sm text-slate-500">No conversation yet.</p>}
            </div>
            <form
              className="mt-6 border-t border-slate-200 pt-5"
              onSubmit={(event) => {
                event.preventDefault()
                commentMutation.mutate()
              }}
            >
              <textarea
                className="input min-h-28"
                value={comment}
                onChange={(event) => setComment(event.target.value)}
                required
                placeholder={isCustomer ? 'Reply to the service team...' : 'Add a response or investigation note...'}
              />
              <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
                {isCustomer ? (
                  <span className="text-xs text-slate-500">Your reply is visible to the service team.</span>
                ) : (
                  <label className="flex items-center gap-2 text-sm text-slate-600">
                    <input
                      type="checkbox"
                      checked={internal}
                      onChange={(event) => setInternal(event.target.checked)}
                    />
                    Internal note
                  </label>
                )}
                <button className="btn-primary" disabled={commentMutation.isPending}>
                  {commentMutation.isPending ? 'Adding...' : internal && !isCustomer ? 'Add internal note' : 'Send reply'}
                </button>
              </div>
            </form>
          </section>
        </main>
        <aside className="space-y-5">
          {availableTransitions.length > 0 && (
            <section className="card">
              <p className="eyebrow">Workflow</p>
              <label className="label mt-4">Transition to</label>
              <select
                className="input"
                value=""
                onChange={(event) => transition.mutate(event.target.value as RequestStatus)}
              >
                <option value="" disabled>Select next status</option>
                {availableTransitions.map((status) => (
                  <option key={status} value={status}>{status.replaceAll('_', ' ')}</option>
                ))}
              </select>
              {transition.isError && (
                <p className="mt-2 text-xs text-red-600">
                  That workflow transition is not allowed from the current status.
                </p>
              )}
            </section>
          )}
          <section className="card space-y-4">
            <p className="eyebrow">Request details</p>
            <Detail label="Reporter" value={item.reporter.full_name} />
            <Detail label="Assignee" value={item.assignee?.full_name ?? 'Unassigned'} />
            <Detail label="SLA target" value={item.due_at ? new Date(item.due_at).toLocaleString() : 'Not set'} />
            <Detail
              label="First response"
              value={item.first_response_at ? new Date(item.first_response_at).toLocaleString() : 'Awaiting response'}
            />
            <Detail label="Created" value={new Date(item.created_at).toLocaleString()} />
            <Detail label="Updated" value={new Date(item.updated_at).toLocaleString()} />
          </section>
        </aside>
      </div>
    </div>
  )
}

function Detail({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">{label}</p>
      <p className="mt-1 text-sm font-medium text-slate-800">{value}</p>
    </div>
  )
}
