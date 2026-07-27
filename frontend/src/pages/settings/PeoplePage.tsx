import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { addOrganizationMember, getOrganizationMembers } from '@/api/serviceCloud'
import Loading from '@/components/common/Loading'
import { useAppSelector } from '@/hooks/useAppSelector'
import type { OrganizationRole } from '@/types'

const assignableRoles: OrganizationRole[] = ['ADMIN', 'AGENT', 'APPROVER', 'CUSTOMER']

export default function PeoplePage() {
  const queryClient = useQueryClient()
  const membership = useAppSelector((state) => state.auth.memberships[0])
  const organizationId = membership?.organization.id ?? ''
  const canManage = membership?.role === 'OWNER' || membership?.role === 'ADMIN'
  const [email, setEmail] = useState('')
  const [role, setRole] = useState<OrganizationRole>('AGENT')
  const members = useQuery({
    queryKey: ['organization-members', organizationId],
    queryFn: () => getOrganizationMembers(organizationId),
    enabled: Boolean(organizationId && canManage),
  })
  const add = useMutation({
    mutationFn: () => addOrganizationMember(organizationId, email, role),
    onSuccess: async () => {
      setEmail('')
      await queryClient.invalidateQueries({ queryKey: ['organization-members', organizationId] })
    },
  })

  if (!canManage) {
    return <div className="card"><h1 className="text-xl font-bold text-slate-950">People and access</h1><p className="mt-2 text-sm text-slate-500">Only workspace owners and administrators can manage organization membership.</p></div>
  }
  if (members.isLoading) return <Loading />

  return (
    <div className="space-y-6">
      <div className="page-heading"><div><p className="eyebrow">Identity and access</p><h1>People and roles</h1><p>Add existing Serviqora users to {membership.organization.name} and assign their operating role.</p></div></div>
      <form className="card grid gap-4 md:grid-cols-[1fr_220px_auto] md:items-end" onSubmit={(event) => { event.preventDefault(); add.mutate() }}>
        <div><label className="label">Registered user email</label><input className="input" type="email" required value={email} onChange={(event) => setEmail(event.target.value)} placeholder="agent@company.com" /></div>
        <div><label className="label">Organization role</label><select className="input" value={role} onChange={(event) => setRole(event.target.value as OrganizationRole)}>{assignableRoles.map((item) => <option key={item} value={item}>{item}</option>)}</select></div>
        <button className="btn-primary" disabled={add.isPending}>{add.isPending ? 'Adding...' : 'Add member'}</button>
        {add.isError && <p className="text-sm text-red-600 md:col-span-3">The user must already have a Serviqora account and must not already belong to this workspace.</p>}
      </form>
      <section className="card overflow-x-auto p-0">
        <table className="min-w-full divide-y divide-slate-200">
          <thead className="bg-slate-50"><tr><th>Person</th><th>Email</th><th>Role</th><th>Added</th></tr></thead>
          <tbody className="divide-y divide-slate-100">
            {members.data?.map((member) => <tr key={member.id}><td className="font-semibold text-slate-900">{member.user.full_name}</td><td>{member.user.email}</td><td><span className="badge bg-primary-50 text-primary-700">{member.role}</span></td><td>{new Date(member.created_at).toLocaleDateString()}</td></tr>)}
          </tbody>
        </table>
      </section>
    </div>
  )
}
