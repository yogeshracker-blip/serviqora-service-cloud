import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { createProject, getProjects } from '@/api/serviceCloud'
import EmptyState from '@/components/common/EmptyState'
import Loading from '@/components/common/Loading'
import { useAppSelector } from '@/hooks/useAppSelector'

export default function ServiceProjectsPage() {
  const queryClient = useQueryClient()
  const memberships = useAppSelector((state) => state.auth.memberships)
  const membership = memberships[0]
  const organizationId = membership?.organization.id ?? ''
  const canManage = membership?.role === 'OWNER' || membership?.role === 'ADMIN'
  const projects = useQuery({ queryKey: ['projects'], queryFn: getProjects })
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({ name: '', key: '', description: '', template: 'IT_SERVICE' })
  const create = useMutation({
    mutationFn: () => createProject({ organization_id: organizationId, ...form }),
    onSuccess: async () => {
      setForm({ name: '', key: '', description: '', template: 'IT_SERVICE' })
      setShowForm(false)
      await queryClient.invalidateQueries({ queryKey: ['projects'] })
    },
  })

  if (projects.isLoading) return <Loading />
  return (
    <div className="space-y-6">
      <div className="page-heading">
        <div><p className="eyebrow">Service architecture</p><h1>Service projects</h1><p>Configure portals, request types, queues, and workflows for each service domain.</p></div>
        {canManage && <button className="btn-primary" onClick={() => setShowForm((value) => !value)}>New service project</button>}
      </div>

      {showForm && canManage && (
        <form className="card grid gap-4 lg:grid-cols-4" onSubmit={(event) => { event.preventDefault(); create.mutate() }}>
          <div className="lg:col-span-2"><label className="label">Name</label><input className="input" required value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} placeholder="IT Help Center" /></div>
          <div><label className="label">Key</label><input className="input uppercase" required maxLength={12} value={form.key} onChange={(event) => setForm({ ...form, key: event.target.value.toUpperCase() })} placeholder="ITH" /></div>
          <div><label className="label">Template</label><select className="input" value={form.template} onChange={(event) => setForm({ ...form, template: event.target.value })}><option value="IT_SERVICE">IT service</option><option value="EMPLOYEE_SERVICE">Employee service</option><option value="CUSTOMER_SERVICE">Customer service</option><option value="SECURITY_OPERATIONS">Security operations</option><option value="CLOUD_OPERATIONS">Cloud operations</option></select></div>
          <div className="lg:col-span-4"><label className="label">Description</label><textarea className="input min-h-24" value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} /></div>
          {create.isError && <p className="text-sm text-red-600 lg:col-span-3">Project creation failed. The key may already exist.</p>}
          <div className="flex justify-end gap-3 lg:col-span-4"><button type="button" className="btn-secondary" onClick={() => setShowForm(false)}>Cancel</button><button className="btn-primary" disabled={create.isPending}>{create.isPending ? 'Creating...' : 'Create project'}</button></div>
        </form>
      )}

      {projects.data?.length ? (
        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {projects.data.map((project) => (
            <Link className="group card transition hover:-translate-y-0.5 hover:border-primary-200 hover:shadow-lg" key={project.id} to={`/service-projects/${project.id}`}>
              <div className="flex items-start justify-between"><div className="grid h-12 w-12 place-items-center rounded-2xl bg-primary-50 font-bold text-primary-700">{project.key.slice(0, 3)}</div><span className="badge bg-emerald-50 text-emerald-700">Portal enabled</span></div>
              <h2 className="mt-5 text-lg font-semibold text-slate-950 group-hover:text-primary-700">{project.name}</h2>
              <p className="mt-2 min-h-10 text-sm leading-5 text-slate-500">{project.description || 'No description supplied.'}</p>
              <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-4 text-xs text-slate-400"><span>{project.template.replaceAll('_', ' ')}</span><span>Open project &rarr;</span></div>
            </Link>
          ))}
        </div>
      ) : <EmptyState title="No service projects" detail="Create a service project to provision a customer portal and default request types." />}
    </div>
  )
}
