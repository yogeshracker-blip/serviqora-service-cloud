export type OrganizationRole = 'OWNER' | 'ADMIN' | 'AGENT' | 'APPROVER' | 'CUSTOMER'

export interface User {
  id: string
  email: string
  full_name: string
  job_title: string | null
  is_active: boolean
  is_email_verified: boolean
  created_at: string
}

export interface Organization {
  id: string
  name: string
  slug: string
  is_active: boolean
  created_at: string
}

export interface Membership {
  organization: Organization
  role: OrganizationRole
}

export interface OrganizationMember {
  id: string
  user: User
  role: OrganizationRole
  created_at: string
}

export interface SessionResponse {
  access_token: string
  token_type: 'bearer'
  user: User
  memberships: Membership[]
}

export type ProjectTemplate =
  | 'IT_SERVICE'
  | 'EMPLOYEE_SERVICE'
  | 'CUSTOMER_SERVICE'
  | 'SECURITY_OPERATIONS'
  | 'CLOUD_OPERATIONS'

export interface ServiceProject {
  id: string
  organization_id: string
  name: string
  key: string
  description: string | null
  template: ProjectTemplate
  portal_enabled: boolean
  created_at: string
  updated_at: string
}

export interface RequestType {
  id: string
  service_project_id: string
  name: string
  description: string | null
  icon: string
  is_active: boolean
  form_schema: Record<string, unknown>
}

export type RequestPriority = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW'
export type RequestStatus =
  | 'OPEN'
  | 'TRIAGED'
  | 'IN_PROGRESS'
  | 'WAITING_FOR_CUSTOMER'
  | 'WAITING_FOR_APPROVAL'
  | 'RESOLVED'
  | 'CLOSED'
  | 'CANCELLED'

export interface ServiceRequest {
  id: string
  organization_id: string
  service_project_id: string
  request_type_id: string
  sequence_number: number
  key: string
  summary: string
  description: string | null
  priority: RequestPriority
  status: RequestStatus
  custom_fields: Record<string, unknown>
  reporter: User
  assignee: User | null
  due_at: string | null
  resolved_at: string | null
  first_response_at: string | null
  created_at: string
  updated_at: string
}

export interface RequestComment {
  id: string
  request_id: string
  author: User
  body: string
  is_internal: boolean
  created_at: string
}

export interface ServiceRequestDetail extends ServiceRequest {
  comments: RequestComment[]
}

export interface DashboardSummary {
  total_requests: number
  open_requests: number
  in_progress_requests: number
  waiting_requests: number
  resolved_requests: number
  unassigned_requests: number
}

export interface PlatformModule {
  name: string
  slug: string
  status: 'available' | 'foundation' | 'roadmap'
  description: string
}
