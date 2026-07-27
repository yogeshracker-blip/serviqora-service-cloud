import { useEffect, useMemo, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { createRequest, getProjects, getRequestTypes } from '@/api/serviceCloud'
import Loading from '@/components/common/Loading'
import type { RequestPriority } from '@/types'

export default function PortalPage() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [searchParams] = useSearchParams()
  const projects = useQuery({ queryKey: ['projects'], queryFn: getProjects })
  const initialProject = searchParams.get('project') ?? ''
  const [projectId, setProjectId] = useState(initialProject)
  const [requestTypeId, setRequestTypeId] = useState('')
  const [summary, setSummary] = useState('')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState<RequestPriority>('MEDIUM')

  useEffect(() => {
    if (!projectId && projects.data?.length) setProjectId(projects.data[0].id)
  }, [projectId, projects.data])

  const requestTypes = useQuery({
    queryKey: ['request-types', projectId],
    queryFn: () => getRequestTypes(projectId),
    enabled: Boolean(projectId),
  })
  useEffect(() => {
    if (requestTypes.data?.length && !requestTypes.data.some((type) => type.id === requestTypeId)) {
      setRequestTypeId(requestTypes.data[0].id)
    }
  }, [requestTypeId, requestTypes.data])

  const selectedType = useMemo(() => requestTypes.data?.find((type) => type.id === requestTypeId), [requestTypeId, requestTypes.data])
  const create = useMutation({
    mutationFn: () => createRequest({ service_project_id: projectId, request_type_id: requestTypeId, summary, description, priority }),
    onSuccess: async (request) => {
      await queryClient.invalidateQueries({ queryKey: ['requests'] })
      navigate(`/requests/${request.id}`)
    },
  })
  if (projects.isLoading) return <Loading />
  if (!projects.data?.length) return <div className="card text-center"><h1 className="text-xl font-bold">Create a service project first</h1><p className="mt-2 text-sm text-slate-500">The portal needs at least one service project and request type.</p></div>

  return (
    <div className="mx-auto max-w-5xl space-y-7">
      <section className="rounded-3xl bg-gradient-to-br from-primary-900 via-slate-900 to-cyan-900 px-7 py-10 text-white shadow-xl md:px-12">
        <p className="eyebrow text-cyan-200">Serviqora Request</p><h1 className="mt-3 text-3xl font-bold">How can we help?</h1><p className="mt-3 max-w-2xl text-sm leading-6 text-slate-300">Choose a service and request type. Your request will enter the correct queue with an auditable workflow.</p>
      </section>
      <form className="card grid gap-6 md:grid-cols-2" onSubmit={(event) => { event.preventDefault(); create.mutate() }}>
        <div><label className="label">Service</label><select className="input" value={projectId} onChange={(event) => setProjectId(event.target.value)}>{projects.data.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}</select></div>
        <div><label className="label">Request type</label><select className="input" value={requestTypeId} onChange={(event) => setRequestTypeId(event.target.value)}>{requestTypes.data?.map((type) => <option key={type.id} value={type.id}>{type.name}</option>)}</select></div>
        {selectedType && <div className="rounded-xl border border-primary-100 bg-primary-50 p-4 text-sm text-primary-900 md:col-span-2"><span className="font-semibold">{selectedType.name}:</span> {selectedType.description}</div>}
        <div className="md:col-span-2"><label className="label">Summary</label><input className="input" minLength={3} required value={summary} onChange={(event) => setSummary(event.target.value)} placeholder="Briefly describe what you need" /></div>
        <div className="md:col-span-2"><label className="label">Details</label><textarea className="input min-h-36" value={description} onChange={(event) => setDescription(event.target.value)} placeholder="Include impact, affected users, timing, and troubleshooting already attempted." /></div>
        <div><label className="label">Business impact</label><select className="input" value={priority} onChange={(event) => setPriority(event.target.value as RequestPriority)}><option value="LOW">Low</option><option value="MEDIUM">Medium</option><option value="HIGH">High</option><option value="CRITICAL">Critical</option></select></div>
        <div className="flex items-end justify-end"><button className="btn-primary w-full md:w-auto" disabled={create.isPending || !requestTypeId}>{create.isPending ? 'Submitting...' : 'Submit request'}</button></div>
        {create.isError && <p className="text-sm text-red-600 md:col-span-2">The request could not be submitted. Verify the selected service and try again.</p>}
      </form>
    </div>
  )
}
