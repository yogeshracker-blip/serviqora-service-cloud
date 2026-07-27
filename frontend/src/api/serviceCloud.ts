import apiClient from './client'
import type {
  DashboardSummary,
  OrganizationMember,
  OrganizationRole,
  PlatformModule,
  RequestPriority,
  RequestStatus,
  RequestType,
  ServiceProject,
  ServiceRequest,
  ServiceRequestDetail,
} from '@/types'

export async function getDashboardSummary(): Promise<DashboardSummary> {
  return (await apiClient.get<DashboardSummary>('/api/v1/dashboard/summary')).data
}

export async function getModules(): Promise<PlatformModule[]> {
  return (await apiClient.get<PlatformModule[]>('/api/v1/modules')).data
}

export async function getProjects(): Promise<ServiceProject[]> {
  return (await apiClient.get<ServiceProject[]>('/api/v1/service-projects')).data
}

export async function getProject(id: string): Promise<ServiceProject> {
  return (await apiClient.get<ServiceProject>(`/api/v1/service-projects/${id}`)).data
}

export async function createProject(payload: {
  organization_id: string
  name: string
  key: string
  description?: string
  template: string
}): Promise<ServiceProject> {
  return (await apiClient.post<ServiceProject>('/api/v1/service-projects', payload)).data
}

export async function getRequestTypes(projectId: string): Promise<RequestType[]> {
  return (await apiClient.get<RequestType[]>(`/api/v1/service-projects/${projectId}/request-types`)).data
}

export async function getRequests(params?: {
  project_id?: string
  status?: RequestStatus
  mine?: boolean
}): Promise<ServiceRequest[]> {
  return (await apiClient.get<ServiceRequest[]>('/api/v1/requests', { params })).data
}

export async function getRequest(id: string): Promise<ServiceRequestDetail> {
  return (await apiClient.get<ServiceRequestDetail>(`/api/v1/requests/${id}`)).data
}

export async function createRequest(payload: {
  service_project_id: string
  request_type_id: string
  summary: string
  description?: string
  priority: RequestPriority
}): Promise<ServiceRequest> {
  return (await apiClient.post<ServiceRequest>('/api/v1/requests', payload)).data
}

export async function transitionRequest(id: string, status: RequestStatus): Promise<ServiceRequest> {
  return (await apiClient.post<ServiceRequest>(`/api/v1/requests/${id}/transitions`, { status })).data
}

export async function addComment(id: string, body: string, isInternal: boolean) {
  return (await apiClient.post(`/api/v1/requests/${id}/comments`, {
    body,
    is_internal: isInternal,
  })).data
}


export async function getOrganizationMembers(organizationId: string): Promise<OrganizationMember[]> {
  return (await apiClient.get<OrganizationMember[]>(`/api/v1/organizations/${organizationId}/members`)).data
}

export async function addOrganizationMember(organizationId: string, email: string, role: OrganizationRole): Promise<OrganizationMember> {
  return (await apiClient.post<OrganizationMember>(`/api/v1/organizations/${organizationId}/members`, { email, role })).data
}
