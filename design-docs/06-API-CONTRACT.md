# API contract

Base path: `/api/v1`

## Authentication

- `POST /auth/register` - create a user, organization, owner membership, access token, and refresh session
- `POST /auth/login` - authenticate and create an access/refresh session
- `POST /auth/refresh` - rotate the server-side refresh session
- `POST /auth/logout` - revoke the current refresh session
- `GET /users/me` - return the current profile

The access token is returned in JSON. The refresh token is held in an HTTP-only cookie scoped to the authentication API path.

## Organizations and access

- `GET /organizations/memberships` - list workspaces available to the current user
- `GET /organizations/{organization_id}/members` - list members; owner/admin only
- `POST /organizations/{organization_id}/members` - add an existing account with a role; owner/admin only

Roles: `OWNER`, `ADMIN`, `AGENT`, `APPROVER`, and `CUSTOMER`.

## Service projects

- `GET /service-projects`
- `POST /service-projects`
- `GET /service-projects/{project_id}`
- `GET /service-projects/{project_id}/request-types`
- `POST /service-projects/{project_id}/request-types`

Project keys are unique inside an organization rather than globally.

## Serviqora Request

- `GET /requests?project_id=&status=&mine=`
- `POST /requests`
- `GET /requests/{request_id}`
- `PATCH /requests/{request_id}`
- `POST /requests/{request_id}/transitions`
- `POST /requests/{request_id}/comments`
- `GET /requests/{request_id}/audit`

Customers can access only their own requests, cannot read internal notes or audit history, and can perform only customer-authorized updates and transitions. Staff visibility and actions are role-controlled.

## Platform

- `GET /dashboard/summary`
- `GET /modules`
- `GET /health`
- `GET /` - product/API metadata

OpenAPI documentation is generated at `/docs` and `/openapi.json`.
