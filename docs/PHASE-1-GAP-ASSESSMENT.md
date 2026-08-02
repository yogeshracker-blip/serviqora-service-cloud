frontend verification is not completed locally:
package.json defines npm run lint and npm run build
docs require npm ci, lint, build, browser smoke tests
no frontend test files or evidence that this has been validated
Backend validation is incomplete:
CI covers ruff + pytest, but not mypy
pyproject.toml has mypy config, but ci.yml does not run mypy app
PostgreSQL validation is missing:
tests use SQLite in conftest.py
docs require PostgreSQL smoke tests
Local Compose baseline has not been proven:
docker-compose.yml and Dockerfile are present
but there's no evidence of end-to-end Compose startup/health validation in repo artifacts
config.py defaults to SQLite, while docs and instructions say PostgreSQL is the supported DB
copilot-instructions.md says backend is PostgreSQL-first, but test harness uses SQLite; this is a hidden mismatch
2. Phase 1 features that are implemented
Backend
Authentication and session flow
auth.py
auth_service.py
Registration creates owner workspace and organization membership
tested by test_auth.py
Refresh token rotation and replay detection
rotate_refresh_token in auth_service.py
tested by test_auth.py
Organizations and memberships
organization.py
organizations.py
Service projects and request types
service_project.py
service_projects.py
project_service.py
Request creation, numbering, and request keys
request.py
request_service.py
Request workflow transitions
request_service.py
Public replies and internal notes
request_service.py
requests.py
Audit history
audit_service.py
requests.py
Tenant-scoped access enforcement via require_membership
access_service.py
Base API routes and health endpoint
main.py
Local dev Compose architecture
docker-compose.yml
Frontend
Auth pages and session restore
LoginPage.tsx
RegisterPage.tsx
App.tsx
Protected routing
ProtectedRoute.tsx
index.tsx
Portal create-request flow
PortalPage.tsx
Request list and detail views
RequestsPage.tsx
RequestDetailPage.tsx
Service project views and create flow
ServiceProjectsPage.tsx
ServiceProjectDetailPage.tsx
People & membership admin page
PeoplePage.tsx
API client and refresh handling
client.ts
serviceCloud.ts
3. Phase 1 features that are incomplete or partially implemented
No pagination or request list limits
request_service.py list_requests returns all rows
UI workflow transition filtering is too broad
RequestDetailPage.tsx shows all staff statuses, not just allowed transitions
Dashboard summary endpoint exists but is not used
dashboard.py
DashboardPage.tsx uses getRequests() instead
No frontend tests or E2E tests
entire frontend tree lacks test files
No real PostgreSQL integration or concurrency tests
conftest.py uses SQLite
No cross-organization negative tenant isolation tests
tests cover same-org flows, not org-to-org denial
No demo/seed data command or script
docs mention it; repo contains none
No standard API error model beyond FastAPI default HTTPException
Frontend ignores request-type form_schema
request type metadata exists in service_project.py
but PortalPage.tsx only uses summary/description/priority
No evidence of accessibility validation
Some UI pages are minimal placeholders
ModulesPage.tsx
4. Backend gaps: test, lint, typing, migration, security
Test
SQLite-only test harness
conftest.py
No PostgreSQL container integration tests
No negative tenant-access tests for:
service project access
request detail access across orgs
membership actions across orgs
Lint / Typing
ruff_check_out.txt reports multiple issues, including:
F821 Undefined name in app/models/organization.py, app/models/request.py, app/models/service_project.py
mypy_out.txt reports type errors in several model files:
app/models/service_project.py
app/models/request.py
app/models/organization.py
app/models/user.py
CI does not run mypy app
Migration
CI validates SQL generation only
ci.yml runs alembic upgrade head --sql
No runtime alembic upgrade head against actual PostgreSQL in CI
local docker-compose.yml does run migrations in container, but repo lacks automated validation
Security
No explicit tests for cross-org denial in:
requests.py
service_projects.py
organizations.py
No tests for unauthorized project creation or member addition by non-manager users
Potential risk from session cookie handling and same-site behavior in frontend dev path, but not clearly proven
5. Frontend gaps: build, lint, routing, authorization, usability
Build / lint
package.json has scripts, but no frontend tests exist
CI does run npm ci, npm run lint, npm run build
local Phase 0 needs verification that npm ci and npm run build actually work
no npm test coverage or component test suite
Routing / authorization
index.tsx covers required paths
PeoplePage.tsx, ServiceProjectsPage.tsx, RequestDetailPage.tsx assume state.auth.memberships[0]
lack robust handling for no memberships or multiple memberships
RequestDetailPage.tsx staff transitions are not filtered by backend policy
DashboardPage.tsx does not use backend dashboard summary API
Usability
request-type dynamic form support is absent
ModulesPage.tsx is just a placeholder
PeoplePage.tsx only supports existing users; no invite flow
no explicit empty-state / error-page consistency beyond minimal messages
no accessibility annotations or keyboard-focused evidence
6. Docker Compose startup / health-check problems
Compose healthchecks are configured:
docker-compose.yml backend health on /health
Dockerfile health on /healthz
nginx.conf.template implements /healthz
Potential startup risk:
Dockerfile builds with ARG VITE_API_URL=""
client.ts sets BASE_URL to import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'
empty string is not nullish, so BASE_URL becomes "" and relies on relative paths. This is likely okay, but it is a fragile assumption that should be explicitly validated
backend container runs migrations on startup:
if alembic upgrade head fails, backend container exits
no actual Compose startup/health pass artifact exists in repo
7. PostgreSQL-specific risks hidden by SQLite tests
with_for_update() semantics differ dramatically
request_service.py uses it when incrementing project.request_counter
auth_service.py uses it for refresh-session locking
SQLite tests do not exercise real row locking, so concurrency risk is hidden
JSON handling differs
request.py custom_fields
service_project.py form_schema
SQLite JSON behavior is not PostgreSQL JSONB/JSON behavior
UUID handling and UniqueConstraint enforcement can differ
20260727_0001_serviqora_foundation.py
ondelete behavior differs between SQLite and PostgreSQL
session.py uses different engine args for SQLite vs PostgreSQL, masking connection/pool issues
8. Tenant-isolation / internal-note privacy risks
Internal-note privacy is implemented correctly in requests.py
get_request() filters out internal comments for customers
list_audit_events() denies customers
Tenant isolation is enforced by require_membership()
access_service.py
Risk remains because tests do not cover cross-org denial
add negative tests for:
request detail access from wrong org
project access from wrong org
member list access from wrong org
UI assumes the logged-in user’s first membership is the current active org
could cause incorrect org context for multi-org users
9. Documentation claims that do not match the code
copilot-instructions.md / docs assert PostgreSQL baseline, but backend tests are SQLite-based.
COMPLETE-PROJECT-DEVELOPMENT-ROADMAP.md and DEVELOPMENT_PLAN.md
claim Phase 0 must include PostgreSQL smoke tests and frontend install/build validation
repo does not show those completed
COMPLETE-PROJECT-DEVELOPMENT-ROADMAP.md and ROADMAP.md promise pagination / bounded lists; code does not include it
COMPLETE-PROJECT-DEVELOPMENT-ROADMAP.md mentions demo/seed data command; none exists
COMPLETE-PROJECT-DEVELOPMENT-ROADMAP.md mentions Playwright E2E; none exists
IMPLEMENTATION_REPORT.md suggests OpenAPI generation validation; CI skips explicit OpenAPI generation
DEVELOPMENT_PLAN.md says backend validation should include mypy app, but CI does not
docs/PRD.md and ROADMAP.md state Phase 1 is “mostly implemented”; the code is a solid foundation, but closure gaps remain in testing, pagination, and frontend verification
10. Prioritized small tasks required to declare Phase 1 complete
Add PostgreSQL integration tests
convert or add a test fixture that runs against a real PostgreSQL container
validate alembic upgrade head and basic DB startup
add concurrency tests for:
project.request_counter increment / duplicate key avoidance
refresh token rotation / reuse detection
Add negative tenant isolation tests
wrong-org access for requests, service projects, and membership endpoints
Add backend pagination / limits
implement paginated /api/v1/requests
add corresponding frontend support if needed
Fix backend lint/type issues
address ruff_check_out.txt
address mypy_out.txt
add mypy app to CI
Improve request-detail UI
restrict staff transition dropdown in RequestDetailPage.tsx to allowed transitions
use backend dashboard/summary in DashboardPage.tsx
Add frontend test coverage
at minimum, add smoke tests for key pages and API flows
Verify Docker Compose end-to-end
run docker compose up --build locally
confirm backend and frontend health checks pass
document any startup issues
Align docs with code
update docs to reflect current Phase 0/1 state
if continuing Phase 1 closure, note missing seed/demo command and no Playwright coverage
