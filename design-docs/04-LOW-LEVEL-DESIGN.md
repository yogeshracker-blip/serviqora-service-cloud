# Low-level design

## Core entities

- `User`: identity and profile
- `Organization`: tenant boundary
- `OrganizationMembership`: user role within a tenant
- `RefreshSession`: revocable refresh-token session
- `ServiceProject`: service domain and portal
- `RequestType`: customer-facing request category and form schema
- `ServiceRequest`: request key, workflow status, priority, reporter, and assignee
- `RequestComment`: public reply or internal agent note
- `AuditEvent`: immutable-style business activity record

## Authorization

- OWNER and ADMIN manage service configuration.
- AGENT handles and transitions requests and can create internal notes.
- APPROVER is reserved for approval workflows and can view organization requests.
- CUSTOMER sees and updates only their own eligible requests.
- Assignees must be service staff in the same organization.

## Workflow

Allowed transitions are defined explicitly in `request_service.py`. Invalid transitions return HTTP 409. Customer transitions are more restrictive than agent transitions.

## Numbering

Each service project owns a counter. Request creation locks the project row, increments the counter, and persists uniqueness constraints on `(service_project_id, sequence_number)` and `(organization_id, key)`.
