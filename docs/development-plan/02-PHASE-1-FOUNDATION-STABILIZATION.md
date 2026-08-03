# Phase 1 - Stabilize the current Serviqora Request foundation

## 1. Objective

Harden the existing working MVP so it can safely support Phase 2 features. This phase does not add Incident, Change, Assets, AI, or advanced automation. It strengthens tenancy, authorization, errors, pagination, migrations, PostgreSQL behavior, frontend resilience, and end-to-end testing.

## 2. Existing implementation to preserve

Current backend routes are under `backend/app/api/v1/endpoints`:

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `GET /api/v1/users/me`
- organization memberships and member administration
- dashboard summary
- service project and request type management
- request listing, creation, detail, update, transition, comments, and audit
- module portfolio

Current entities:

- `User`
- `Organization`
- `OrganizationMembership`
- `RefreshSession`
- `ServiceProject`
- `RequestType`
- `ServiceRequest`
- `RequestComment`
- `AuditEvent`

Do not replace this foundation with a new framework.

## 3. Required result

- Cross-tenant access is denied and tested for every endpoint.
- Authorization is centralized and documented.
- Customer-safe serializers cannot leak internal notes.
- API errors use a standard contract and correlation ID.
- list endpoints use pagination, filters, and deterministic sorting.
- PostgreSQL integration tests prove transactions, constraints, and concurrency.
- frontend roles, errors, loading, and session expiry are tested.
- Playwright proves the complete owner/agent/customer workflow.
- implementation status and API documentation match the code.

## 4. Create the branch

```powershell
git switch main
git pull
git switch -c security/phase-1-foundation-stabilization
```

Create a work log:

```powershell
New-Item -ItemType Directory -Force reports | Out-Null
@"
Phase 1 work log
Started: $(Get-Date -Format o)
Branch: $(git branch --show-current)
"@ | Set-Content reports\phase-1-worklog.txt
```

## 5. Run the baseline before editing

```powershell
podman compose up --build -d
podman compose ps

Push-Location backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app
Pop-Location

Push-Location frontend
npm ci
npm run lint
npm run build
Pop-Location
```

Record results in the work log. Do not mix baseline failures with Phase 1 changes.

## 6. Create a Phase 1 implementation plan in Copilot

In VS Code Copilot Chat:

1. Select **Plan** mode.
2. Select an approved Claude model.
3. Attach the repository.
4. Paste:

```text
Plan Phase 1 foundation stabilization only. Read
backend/app/models, backend/app/services, backend/app/api/v1/endpoints,
backend/app/schemas, backend/tests, frontend/src, design-docs/06-API-CONTRACT.md,
docs/AUTHORIZATION-MATRIX.md, and
 docs/development-plan/02-PHASE-1-FOUNDATION-STABILIZATION.md.

Do not edit files. Produce a task sequence for centralized authorization,
tenant-isolation tests, API error standardization, correlation IDs, pagination,
PostgreSQL integration tests, frontend tests, and Playwright. Reference exact
files and identify breaking API changes.
```

Review the plan. Split it into separate pull requests when the proposed diff is too large.

## 7. Workstream 1 - Inventory tenant-owned data

Create `docs/TENANT-BOUNDARY-INVENTORY.md`.

For every entity record:

| Entity | Direct organization ID | Indirect parent | Required scope rule |
|---|---:|---|---|
| Organization | self | none | user must have membership |
| Membership | yes | Organization | same organization |
| ServiceProject | yes | Organization | membership and role |
| RequestType | indirect | ServiceProject | resolve project and organization |
| ServiceRequest | yes | Project | organization plus request access |
| RequestComment | indirect | ServiceRequest | request access and internal-note policy |
| AuditEvent | yes | entity | staff access only unless explicitly customer-safe |
| RefreshSession | user scoped | User | current user or security administrator |

Search all queries:

```powershell
git grep -n "select(" -- backend\app
git grep -n "session.get\|db.get" -- backend\app
git grep -n "organization_id" -- backend\app
```

For each route, confirm the organization is resolved from authenticated membership and not trusted only from request payload.

## 8. Workstream 2 - Centralize authorization

### 8.1 Create package structure

```powershell
New-Item -ItemType Directory -Force backend\app\authorization | Out-Null
New-Item -ItemType File backend\app\authorization\__init__.py -Force | Out-Null
New-Item -ItemType File backend\app\authorization\policies.py -Force | Out-Null
New-Item -ItemType File backend\app\authorization\request_policy.py -Force | Out-Null
New-Item -ItemType File backend\app\authorization\project_policy.py -Force | Out-Null
```

### 8.2 Policy design

Policies should receive already-loaded domain objects and a membership context. Do not hide database queries inside decorators that are difficult to test.

Recommended operations:

```text
organization.manage_members
project.create
project.configure
request.create
request.view
request.update_fields
request.assign
request.transition
request.comment_public
request.comment_internal
request.view_audit
```

Example interface:

```python
@dataclass(frozen=True)
class AccessContext:
    user_id: UUID
    organization_id: UUID
    role: OrganizationRole


def can_add_internal_note(context: AccessContext) -> bool:
    return context.role in {
        OrganizationRole.OWNER,
        OrganizationRole.ADMIN,
        OrganizationRole.AGENT,
    }
```

### 8.3 Refactor routes/services

Update:

- `backend/app/services/access_service.py`
- `backend/app/services/project_service.py`
- `backend/app/services/request_service.py`
- organization member routes

Keep route handlers thin:

```text
Authenticate
-> resolve membership/access context
-> load tenant-scoped entity
-> evaluate policy
-> call service
-> return role-safe schema
```

### 8.4 Test authorization directly

Create:

```text
backend/tests/unit/test_authorization_policies.py
```

Test every role and operation with parameterized tests.

## 9. Workstream 3 - Create the authorization matrix

Create or update `docs/AUTHORIZATION-MATRIX.md` with:

| Operation | Owner | Admin | Agent | Approver | Customer |
|---|---:|---:|---:|---:|---:|
| Manage members | Yes | Yes | No | No | No |
| Create project | Yes | Yes | No | No | No |
| Configure request type | Yes | Yes | No | No | No |
| Submit request | Yes | Yes | Yes | Yes | Yes |
| View all project requests | Yes | Yes | Yes | approval scope | No |
| View own request | Yes | Yes | Yes | Yes | Yes |
| Assign request | Yes | Yes | Yes | No | No |
| Add internal note | Yes | Yes | Yes | explicit limited policy | No |
| Public reply | Yes | Yes | Yes | explicit limited policy | own request |
| Approve | Yes | Yes | optional | Yes | configured requester action only |
| Transition | Yes | Yes | Yes | approved transition only | customer transitions only |
| View audit | Yes | Yes | Yes | limited | customer-safe timeline only |

For ambiguous operations, define the exact policy before writing code.

## 10. Workstream 4 - Tenant-isolation tests

### 10.1 Test structure

Create:

```text
backend/tests/integration/test_tenant_isolation.py
backend/tests/integration/test_request_privacy.py
backend/tests/integration/test_authorization_matrix.py
```

### 10.2 Required test data

Each test should create:

- Organization A owner, agent, customer
- Organization B owner, agent, customer
- one project and request in each organization
- public and internal comments

### 10.3 Mandatory negative cases

Test that Organization A cannot:

- list Organization B projects
- get Organization B project by UUID
- list Organization B request types
- create a request in Organization B project
- retrieve Organization B request by UUID
- update or transition Organization B request
- comment on Organization B request
- view Organization B audit history
- add a member to Organization B

Test customer restrictions:

- customer cannot view agent queue
- customer cannot set assignee
- customer cannot set restricted priority when policy disallows it
- customer cannot add `is_internal=true`
- customer cannot retrieve internal comments
- customer cannot retrieve agent-only audit data

Return `404` for cross-tenant entity discovery where revealing existence would leak information; use `403` when the entity is already legitimately known and the operation is forbidden. Document the decision.

## 11. Workstream 5 - Standard API errors and correlation IDs

### 11.1 Create common error module

Create:

```text
backend/app/common/__init__.py
backend/app/common/errors.py
backend/app/common/correlation.py
```

Standard response:

```json
{
  "error": {
    "code": "REQUEST_NOT_FOUND",
    "message": "The requested service request was not found.",
    "correlation_id": "01J...",
    "details": {}
  }
}
```

### 11.2 Add middleware

In `backend/app/main.py`:

1. Read an incoming `X-Correlation-ID` when valid, otherwise generate one.
2. Store it in request state/context.
3. Return it in the response header.
4. Include it in structured logs and errors.

### 11.3 Add exception handlers

Handle:

- domain validation/conflict
- authentication
- authorization
- not found
- rate limiting later
- unexpected exceptions without exposing stack traces

### 11.4 Frontend handling

Update `frontend/src/api/client.ts` to normalize the error contract.

Create:

```text
frontend/src/types/errors.ts
frontend/src/components/common/ErrorState.tsx
frontend/src/components/common/ToastProvider.tsx
```

Display the correlation ID in a support-friendly error detail, not as the primary message.

## 12. Workstream 6 - Pagination, filtering, and sorting

### 12.1 Define shared API models

Create backend schemas:

```text
PageMeta
PaginatedResponse[T]
RequestListFilters
```

Recommended request query parameters:

```text
page=1
page_size=25
sort=-created_at
status=OPEN
priority=HIGH
assignee_id=<uuid>
reporter_id=<uuid>
service_project_id=<uuid>
request_type_id=<uuid>
created_from=<ISO-8601>
created_to=<ISO-8601>
search=<text>
mine=true
sla_state=AT_RISK
```

Limit `page_size`, for example 1-100.

### 12.2 Database query order

1. Establish access scope.
2. Apply organization and role filters.
3. Apply user-supplied filters.
4. Apply safe, allow-listed sorting.
5. Count total using a separate count query or efficient window strategy.
6. Apply offset/limit.

Never apply pagination before tenant and permission filtering.

### 12.3 API response

```json
{
  "items": [],
  "meta": {
    "page": 1,
    "page_size": 25,
    "total_items": 0,
    "total_pages": 0
  }
}
```

This is a breaking change from the current raw list response. Update frontend and `design-docs/06-API-CONTRACT.md` in the same pull request.

### 12.4 Frontend

Update:

- `frontend/src/api/serviceCloud.ts`
- `frontend/src/types/index.ts`
- `RequestsPage.tsx`
- service project list when pagination is added

Add URL query-string synchronization so queue links are shareable.

## 13. Workstream 7 - PostgreSQL integration test environment

### 13.1 Add a test Compose file

Create `docker-compose.test.yml`:

```yaml
services:
  postgres-test:
    image: postgres:17-alpine
    environment:
      POSTGRES_DB: serviqora_test
      POSTGRES_USER: serviqora_test
      POSTGRES_PASSWORD: local-test-only
    ports:
      - "55432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U serviqora_test -d serviqora_test"]
      interval: 2s
      timeout: 3s
      retries: 30
```

### 13.2 Start test database

```powershell
podman compose -f docker-compose.test.yml up -d
podman compose -f docker-compose.test.yml ps
```

### 13.3 Configure pytest

Use an environment variable such as:

```powershell
$env:TEST_DATABASE_URL = "postgresql+asyncpg://serviqora_test:local-test-only@localhost:55432/serviqora_test"
```

Add PostgreSQL fixtures that:

1. create a temporary database schema or clean database
2. run Alembic `upgrade head`
3. start a transaction per test where practical
4. truncate/reset safely when transaction isolation is insufficient

### 13.4 Mandatory PostgreSQL tests

- migration from empty database
- unique organization/project key
- unique request sequence
- refresh token hash uniqueness
- foreign-key delete behavior
- JSON custom fields
- timezone-aware timestamps
- concurrent request creation
- transaction rollback on failed audit or domain operation

### 13.5 Concurrency test

Run at least 20 concurrent request creations against one project and assert:

- no duplicate sequence number
- no duplicate request key
- all transactions commit or fail explicitly
- final project counter equals successful creations

## 14. Workstream 8 - Migration quality

For every schema change:

```powershell
Set-Location backend
alembic revision --autogenerate -m "phase 1 stabilization"
```

Review the generated migration manually.

Test upgrade:

```powershell
alembic upgrade head
alembic current
alembic history
```

Test downgrade only when the migration is safely reversible:

```powershell
alembic downgrade -1
alembic upgrade head
```

For destructive changes, document a forward-only rollback using restore or compensating migration.

## 15. Workstream 9 - Frontend test foundation

### 15.1 Add test dependencies

Use a separate branch/commit and install compatible versions:

```powershell
Set-Location frontend
npm install --save-dev vitest jsdom @testing-library/react @testing-library/jest-dom @testing-library/user-event msw
```

Update scripts:

```json
"test": "vitest run",
"test:watch": "vitest",
"test:coverage": "vitest run --coverage"
```

### 15.2 Create test setup

```text
frontend/src/test/setup.ts
frontend/src/test/server.ts
frontend/src/test/render.tsx
```

Provide Router, QueryClient, and Redux providers in `render.tsx`.

### 15.3 Required tests

- protected route redirects unauthenticated user
- owner/admin sees member administration
- customer does not see internal-note control
- customer response does not render internal comments even if a malicious mock includes them
- request page shows loading, empty, success, and standard error state
- session refresh failure returns user to login
- pagination and filters update query parameters
- form prevents invalid submission

## 16. Workstream 10 - Playwright end-to-end tests

### 16.1 Install

```powershell
Set-Location frontend
npm install --save-dev @playwright/test
npx playwright install chromium
```

### 16.2 Create structure

```text
tests/e2e/playwright.config.ts
tests/e2e/specs/request-lifecycle.spec.ts
tests/e2e/fixtures/
tests/e2e/README.md
```

The test should run against a disposable Compose environment and seeded users or API-created fixtures.

### 16.3 Required full flow

1. Register owner and workspace.
2. Create project.
3. Create agent/customer identities or invite them when Phase 2 invitation is not yet available.
4. Owner adds memberships.
5. Customer signs in.
6. Customer submits request.
7. Agent signs in.
8. Agent sees request in queue.
9. Agent adds internal note.
10. Customer signs in and cannot see internal note.
11. Agent adds public response.
12. Customer sees response.
13. Agent transitions request to resolved.
14. Audit history contains expected staff events.

Save screenshots and traces only on failure.

## 17. Workstream 11 - Session and security hardening

Verify existing refresh rotation in `auth_service.py` and add:

- logout all sessions endpoint
- list own sessions endpoint without token hashes
- revoke specific session endpoint
- session metadata and last-used time when appropriate
- inactive user rejection during access and refresh
- password change revokes prior sessions
- rate-limit interface for login/refresh, implemented before public production

Add tests for:

- replayed refresh token invalidates token family according to documented policy
- revoked token cannot refresh
- expired token cannot refresh
- inactive user cannot refresh
- logout clears cookie and revokes session

## 18. Workstream 12 - Audit model rules

Define required events:

```text
auth.login.success
auth.login.failure
auth.session.refresh
auth.session.revoke
organization.member.added
organization.member.role_changed
service_project.created
request.created
request.assigned
request.field_changed
request.transitioned
request.comment.public_added
request.comment.internal_added
```

Never store passwords, access tokens, refresh tokens, full sensitive attachment content, or unnecessary personal data in `event_data`.

## 19. GUI validation in browser

Create two browser profiles or use normal/incognito windows.

### Owner/agent window

1. Sign in as owner.
2. Open People and add agent/customer.
3. Create a project.
4. Open Requests and apply filters.
5. Open request detail.
6. Add internal note.
7. Transition status.
8. Verify audit timeline.

### Customer window

1. Sign in as customer.
2. Confirm agent navigation is hidden.
3. Open own request.
4. Confirm internal note is absent.
5. Add public reply.
6. Attempt direct URLs for restricted pages and confirm safe denial.

### Developer Tools

- Confirm responses use the standard error contract.
- Confirm `X-Correlation-ID` exists.
- Confirm paginated responses include `items` and `meta`.
- Confirm internal comments never appear in customer network payloads.

## 20. Update documentation

Update:

- `design-docs/06-API-CONTRACT.md`
- `docs/IMPLEMENTATION-STATUS-MATRIX.md`
- `docs/AUTHORIZATION-MATRIX.md`
- `docs/TEST-STRATEGY.md`
- `SECURITY.md`
- `CHANGELOG.md`

Do not mark Phase 1 complete until the end-to-end and PostgreSQL tests pass.

## 21. Run complete validation

```powershell
Push-Location backend
.\.venv\Scripts\Activate.ps1
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app
Pop-Location

Push-Location frontend
npm ci
npm run test
npm run lint
npm run build
Pop-Location

podman compose up --build -d
npx playwright test --config tests/e2e/playwright.config.ts
```

Run CI by pushing the branch and inspect GitHub Actions.

## 22. Troubleshooting

### Cross-tenant test returns 403 instead of 404

Review the documented existence-disclosure policy. Do not change status codes only to satisfy a test; align policy, code, and tests.

### Customer still sees internal note

Check all layers:

1. query filters
2. response schema construction
3. service serialization
4. frontend rendering
5. cache/query key isolation

The backend payload must exclude it; frontend hiding alone is insufficient.

### Pagination count is incorrect

Ensure count uses the same tenant and role filters as the item query. Print compiled SQL only in local debugging; do not log sensitive values in production.

### PostgreSQL concurrency test deadlocks

- Keep transactions short.
- Lock only the project counter row.
- Use deterministic lock order.
- Retry serialization/deadlock errors only through a bounded policy.

### Playwright test is flaky

- Wait for visible user outcomes, not arbitrary sleeps.
- Use stable accessible locators.
- Reset test data.
- Save trace on retry.
- Avoid sharing one account between parallel tests unless designed for it.

## 23. Rollback

### Code rollback

```powershell
git log --oneline
git revert <commit-sha>
```

### Migration rollback

Use `alembic downgrade` only after verifying data safety. For a production data migration, create a compensating forward migration or restore a validated backup.

### API compatibility rollback

If pagination is introduced, deploy backend and frontend together or temporarily support a compatibility response/version. Do not leave mismatched contracts.

## 24. Definition of done

- [ ] Tenant boundary inventory is complete.
- [ ] Central policies replace scattered high-risk role checks.
- [ ] Authorization matrix is implemented and tested.
- [ ] Every route has cross-tenant negative coverage.
- [ ] Customers cannot receive internal notes in any payload.
- [ ] Standard errors and correlation IDs work.
- [ ] Pagination/filtering/sorting are implemented.
- [ ] PostgreSQL migrations and integration tests pass.
- [ ] Concurrency numbering test passes.
- [ ] Frontend component tests pass.
- [ ] Playwright request lifecycle passes.
- [ ] Session and audit controls are documented and tested.
- [ ] CI is green.
- [ ] Documentation and implementation status are current.

## 25. Recommended pull-request split

1. `security: centralize authorization and tenant isolation`
2. `feat: standardize API errors and correlation IDs`
3. `feat: add pagination and filtering`
4. `test: add PostgreSQL integration and concurrency coverage`
5. `test: add frontend and Playwright foundations`
6. `security: complete session and audit hardening`

Do not ask an AI agent to implement all six in one uncontrolled change.
