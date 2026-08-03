# Phase 2 - Production-mature Serviqora Request and Azure development deployment

## 1. Objective

Convert the stabilized Request foundation into a usable service-desk product. Implement user invitations and teams, attachments, versioned dynamic forms, configurable queues, a business-calendar SLA engine, durable notifications, operational reporting, background processing, and a validated Azure development environment.

## 2. Prerequisite gate

Do not begin until Phase 1 is complete:

- tenant-isolation tests pass
- authorization matrix is enforced
- standard API errors and correlation IDs exist
- list endpoints are paginated
- PostgreSQL integration and concurrency tests pass
- frontend component and Playwright tests exist

## 3. Recommended pull-request sequence

Do not implement all of Phase 2 in one branch.

```text
2.1 invitations, teams, and assignment groups
2.2 attachment storage and scanning state
2.3 versioned dynamic request forms
2.4 configurable queues and bulk operations
2.5 business calendars and SLA engine
2.6 transactional outbox and worker
2.7 notification channels and email
2.8 reporting and satisfaction
2.9 Azure development deployment and CI/CD
```

## 4. Common branch workflow

```powershell
git switch main
git pull
git switch -c feat/phase-2-invitations-teams
```

At the start of each workstream:

```powershell
podman compose up --build -d
Push-Location backend
.\.venv\Scripts\Activate.ps1
pytest
Pop-Location
Push-Location frontend
npm run lint
npm run build
Pop-Location
```

## 5. Workstream 2.1 - Invitations, teams, and assignment groups

### 5.1 Data model

Create files:

```text
backend/app/models/team.py
backend/app/models/invitation.py
backend/app/schemas/team.py
backend/app/schemas/invitation.py
backend/app/services/team_service.py
backend/app/services/invitation_service.py
backend/app/api/v1/endpoints/teams.py
backend/app/api/v1/endpoints/invitations.py
```

Recommended tables:

```text
teams
- id
- organization_id
- name
- description
- is_active
- created_at
- updated_at

team_members
- id
- team_id
- user_id
- is_team_lead
- created_at
- unique(team_id, user_id)

assignment_groups
- id
- organization_id
- service_project_id nullable
- team_id nullable
- name
- description
- routing_email nullable
- is_active

user_invitations
- id
- organization_id
- email
- role
- invited_by_id
- token_hash
- expires_at
- accepted_at nullable
- revoked_at nullable
- created_at
```

Add organization IDs directly to tables where cross-project organization queries will be common.

### 5.2 Migration

```powershell
Set-Location backend
alembic revision --autogenerate -m "add teams assignment groups and invitations"
```

Review:

- foreign keys use correct delete behavior
- token hash is unique
- invitation lookup indexes exist
- email normalization is consistent
- tenant-scoped uniqueness is defined

Test:

```powershell
alembic upgrade head
alembic downgrade -1
alembic upgrade head
```

### 5.3 Invitation security

- Generate at least 32 random bytes.
- Store only a SHA-256 or stronger one-way hash.
- Return/send the raw token only once.
- Expire invitations.
- Revoke prior active invitation when policy requires.
- Do not reveal whether an email belongs to another tenant.
- Audit create, resend, revoke, and accept.

### 5.4 API routes

```text
POST   /api/v1/organizations/{organization_id}/invitations
GET    /api/v1/organizations/{organization_id}/invitations
POST   /api/v1/invitations/{token}/accept
POST   /api/v1/organizations/{organization_id}/invitations/{id}/resend
DELETE /api/v1/organizations/{organization_id}/invitations/{id}

POST   /api/v1/organizations/{organization_id}/teams
GET    /api/v1/organizations/{organization_id}/teams
GET    /api/v1/organizations/{organization_id}/teams/{id}
PATCH  /api/v1/organizations/{organization_id}/teams/{id}
POST   /api/v1/organizations/{organization_id}/teams/{id}/members
DELETE /api/v1/organizations/{organization_id}/teams/{id}/members/{user_id}
```

### 5.5 Frontend

Create:

```text
frontend/src/pages/settings/TeamsPage.tsx
frontend/src/pages/settings/InvitationsPage.tsx
frontend/src/features/teams/
frontend/src/features/invitations/
```

Update navigation only for Owner/Admin.

GUI acceptance:

1. Owner opens **Settings > People**.
2. Selects **Invite user**.
3. Enters email and role.
4. Pending invitation appears.
5. Owner can resend or revoke.
6. New user opens invite link and sets password/profile.
7. User appears as active member.
8. Owner creates team and assignment group.
9. Adds agent to team.
10. Agent can be assigned through the group.

### 5.6 Tests

- token is stored hashed
- expired/revoked token fails
- invite cannot be accepted twice
- admin cannot create owner unless policy allows
- customer cannot list invitations or teams
- cross-tenant invitation ID is not discoverable
- duplicate team membership is rejected

## 6. Workstream 2.2 - Attachments

### 6.1 Architecture

```text
Browser
 -> multipart upload API
 -> authorization and metadata validation
 -> AttachmentStorage interface
 -> local filesystem in development OR Azure Blob in Azure
 -> scan status
 -> metadata row
 -> audit event
```

Never store large file bytes in PostgreSQL.

### 6.2 Add dependencies

```powershell
Set-Location backend
pip install "azure-storage-blob>=12,<13" "azure-identity>=1,<2" "python-magic>=0.4,<1"
pip freeze | Out-Null
```

Update `pyproject.toml`, `requirements.txt`, and lock strategy used by the project. On Windows, MIME detection may use trusted client headers plus server-side signature checks rather than relying only on `python-magic`; document platform behavior.

### 6.3 Model

Create `backend/app/models/attachment.py`:

```text
attachments
- id
- organization_id
- request_id
- uploaded_by_id
- storage_provider
- storage_key
- original_filename
- content_type
- size_bytes
- sha256
- scan_status (PENDING, CLEAN, INFECTED, FAILED, NOT_CONFIGURED)
- scan_details safe metadata
- created_at
- deleted_at nullable
```

Indexes:

- organization/request
- storage key unique
- hash when deduplication is later required

### 6.4 Storage interface

Create:

```text
backend/app/storage/base.py
backend/app/storage/local.py
backend/app/storage/azure_blob.py
backend/app/services/attachment_service.py
```

Interface operations:

```text
put(stream, key, content_type)
open(key)
delete(key)
create_download_reference(key, expiry)
```

Local storage root must be outside source-controlled files and mounted as a Compose volume.

### 6.5 Configuration

Add settings:

```text
ATTACHMENT_PROVIDER=local
ATTACHMENT_LOCAL_PATH=/data/attachments
ATTACHMENT_MAX_BYTES=20971520
ATTACHMENT_ALLOWED_TYPES=[...]
AZURE_STORAGE_ACCOUNT_NAME=
AZURE_STORAGE_CONTAINER_NAME=attachments
```

Use `DefaultAzureCredential`/managed identity in Azure. Do not store storage account keys in the app when identity-based access is available.

### 6.6 Upload API

```text
POST /api/v1/requests/{request_id}/attachments
GET  /api/v1/requests/{request_id}/attachments
GET  /api/v1/requests/{request_id}/attachments/{attachment_id}/download
DELETE /api/v1/requests/{request_id}/attachments/{attachment_id}
```

Process:

1. authorize request access
2. stream and enforce size limit
3. sanitize filename for display; never use it as the storage key
4. calculate SHA-256 while streaming
5. detect/validate allowed type
6. write to quarantine/pending location
7. create metadata with `PENDING`
8. enqueue scan event
9. allow download only when status is permitted by policy
10. audit upload/delete/download-sensitive operations

### 6.7 Frontend

Create:

```text
frontend/src/features/attachments/AttachmentList.tsx
frontend/src/features/attachments/AttachmentUploader.tsx
frontend/src/features/attachments/AttachmentStatus.tsx
```

Add drag/drop and keyboard-accessible browse control. Display size and scan status. Never render uploaded HTML/SVG inline without a safe policy.

### 6.8 Local Compose

Add a named volume and setting:

```yaml
backend:
  environment:
    ATTACHMENT_PROVIDER: local
    ATTACHMENT_LOCAL_PATH: /data/attachments
  volumes:
    - attachment_data:/data/attachments
```

### 6.9 Azure portal verification

After deployment:

1. Open the Serviqora storage account.
2. Select **Data storage > Containers**.
3. Verify the `attachments` container exists and private access is enforced.
4. Select **Access Control (IAM)**.
5. Confirm the workload identity has the least-privilege Blob data role.
6. Confirm public blob access is disabled.
7. Review Defender for Storage/malware scanning options available to the subscription and region.

### 6.10 Tests

- too-large upload rejected without partial accessible file
- disallowed content type rejected
- filename path traversal is harmless
- cross-tenant download denied
- customer cannot access another customer's request attachment
- infected/pending attachment not downloadable
- deleted metadata/file behavior is consistent
- storage failure rolls back or creates recoverable state

## 7. Workstream 2.3 - Versioned dynamic request forms

### 7.1 Why versioning is mandatory

A request submitted today must retain the field definitions used at submission even after an administrator edits the form later.

### 7.2 Tables

```text
form_definitions
- id
- organization_id
- service_project_id
- request_type_id unique active relationship
- name

form_versions
- id
- form_definition_id
- version_number
- status (DRAFT, PUBLISHED, RETIRED)
- published_at
- created_by_id
- unique(form_definition_id, version_number)

form_fields
- id
- form_version_id
- field_key
- label
- field_type
- help_text
- required
- display_order
- configuration JSON
- validation JSON
- visibility_rule JSON

form_field_options
- id
- field_id
- value
- label
- display_order
- is_active

request_field_values
- id
- organization_id
- request_id
- form_version_id
- field_key
- value_json
```

### 7.3 Supported field order

Implement incrementally:

1. single-line text
2. multiline text
3. number
4. date/date-time
5. single select
6. multi-select
7. boolean
8. user selector
9. attachment reference
10. asset reference in Phase 4

Do not begin with arbitrary executable expressions. Use a constrained JSON rule language.

### 7.4 Backend

Create:

```text
backend/app/models/forms.py
backend/app/schemas/forms.py
backend/app/services/form_service.py
backend/app/services/form_validation_service.py
backend/app/api/v1/endpoints/forms.py
```

API:

```text
GET  /api/v1/service-projects/{project_id}/request-types/{type_id}/form
POST /api/v1/service-projects/{project_id}/request-types/{type_id}/form/versions
PATCH /api/v1/forms/versions/{version_id}
POST /api/v1/forms/versions/{version_id}/publish
GET  /api/v1/forms/versions/{version_id}/preview
```

On request creation:

1. load published form version
2. validate payload server-side
3. persist form version ID and normalized field values
4. store a safe snapshot if required for audit/read stability

### 7.5 Frontend form builder

Create:

```text
frontend/src/pages/projects/RequestFormBuilderPage.tsx
frontend/src/features/forms/FormBuilder.tsx
frontend/src/features/forms/FormRenderer.tsx
frontend/src/features/forms/FieldEditor.tsx
frontend/src/features/forms/FormPreview.tsx
```

GUI flow:

1. Admin opens Service Project.
2. Opens Request Types.
3. Selects **Edit form**.
4. Adds/reorders fields.
5. Configures required, options, and validation.
6. Selects **Preview**.
7. Saves draft.
8. Selects **Publish** and confirms.
9. Portal immediately renders the published version.
10. Existing requests continue showing their historical form version.

### 7.6 Tests

- draft changes do not affect active portal
- published version is immutable or copied-on-edit
- server rejects unknown/invalid fields
- required and conditional fields enforced server-side
- customer cannot submit hidden internal field
- old request retains old form semantics

## 8. Workstream 2.4 - Configurable queues and bulk operations

### 8.1 Tables

```text
queue_definitions
- id
- organization_id
- service_project_id nullable
- name
- description
- owner_type
- owner_id nullable
- filter_json
- sort_json
- visible_columns_json
- is_system
- is_active

queue_permissions
- queue_id
- role/team/user reference
- access_level
```

### 8.2 Filter language

Use allow-listed fields/operators, not raw SQL.

Example:

```json
{
  "all": [
    {"field": "status", "operator": "in", "value": ["OPEN", "TRIAGED"]},
    {"field": "assignee_id", "operator": "is_null"}
  ]
}
```

Compile to SQLAlchemy expressions through a controlled mapping.

### 8.3 API

```text
POST   /api/v1/queues
GET    /api/v1/queues
GET    /api/v1/queues/{id}/items
PATCH  /api/v1/queues/{id}
DELETE /api/v1/queues/{id}
POST   /api/v1/requests/bulk/assign
POST   /api/v1/requests/bulk/transition
POST   /api/v1/requests/bulk/priority
```

Bulk operations require:

- maximum item limit
- per-item authorization
- atomic or explicitly partial-result semantics
- idempotency key
- audit events
- response showing success/failure per item when partial

### 8.4 Frontend

Create queue sidebar, filter builder, columns, sorting, saved views, row selection, and bulk action confirmation.

GUI:

1. Agent opens Requests.
2. Selects system queue **Unassigned**.
3. Creates saved queue **High priority at risk**.
4. Chooses fields and sort.
5. Admin shares with an assignment group.
6. Agent selects multiple requests.
7. Performs bulk assignment.
8. Result dialog shows successes/failures.

### 8.5 Tests

- filter compiler rejects unknown field/operator
- queue remains tenant scoped
- shared queue authorization works
- bulk operation cannot smuggle unauthorized IDs
- idempotent retry does not apply transition twice

## 9. Workstream 2.5 - Business calendars and SLA engine

### 9.1 Replace simple due-date logic

Current `due_at` is a basic target. Keep it for compatibility during migration, but introduce explicit SLA entities.

### 9.2 Tables

```text
business_calendars
- id
- organization_id
- name
- timezone
- is_default

calendar_working_periods
- calendar_id
- weekday
- start_local_time
- end_local_time

calendar_holidays
- calendar_id
- date
- name
- is_working_override

sla_policies
- id
- organization_id
- service_project_id
- name
- priority
- start_condition
- stop_condition
- pause_condition
- is_active

sla_policy_metrics
- id
- policy_id
- metric_type (FIRST_RESPONSE, RESOLUTION, CUSTOM)
- target_minutes
- warning_minutes_before
- business_calendar_id

sla_instances
- id
- organization_id
- request_id
- metric_id
- state
- started_at
- due_at
- paused_at
- elapsed_business_seconds
- remaining_business_seconds
- breached_at
- completed_at

sla_events
- instance_id
- event_type
- event_at
- state_before
- state_after
- details
```

### 9.3 Calculation library

Create:

```text
backend/app/slas/calendar.py
backend/app/slas/calculator.py
backend/app/slas/evaluator.py
backend/app/slas/service.py
```

Test thoroughly for:

- time zones
- daylight-saving transitions
- overnight schedules
- holidays
- pause/resume
- priority changes
- reopened requests
- multiple overlapping policies

Use UTC for persisted timestamps and IANA time-zone names for calendars.

### 9.4 Worker requirement

The engine must not depend on a user loading a page. Phase 2.6 creates a durable worker. Before that, implement event-driven recalculation on request changes and schedule warnings/breaches through outbox records.

### 9.5 API/UI

```text
GET/POST/PATCH business calendars
GET/POST/PATCH SLA policies
GET request SLA state
GET SLA reports
```

Admin GUI:

1. Open Service Project settings.
2. Select **Calendars**.
3. Choose timezone.
4. Define working days/hours and holidays.
5. Create SLA policy.
6. Define response and resolution targets per priority.
7. Define pause status such as `WAITING_FOR_CUSTOMER`.
8. Preview calculation with a sample start time.
9. Publish policy.

Agent GUI shows:

- target time
- time remaining
- paused/running/breached state
- history

### 9.6 Tests

Build a table-driven suite with frozen time. Include India Standard Time and at least one DST-observing timezone.

## 10. Workstream 2.6 - Transactional outbox and worker

### 10.1 Why

Notifications, SLA timers, scans, automation, integrations, and AI later need durable asynchronous processing. Do not call external services inside the database transaction that creates a request.

### 10.2 Tables

```text
outbox_events
- id
- organization_id
- event_type
- aggregate_type
- aggregate_id
- payload
- occurred_at
- available_at
- locked_at
- locked_by
- attempts
- processed_at
- last_error

dead_letter_events
- source_event_id
- failure_reason
- payload
- moved_at
```

### 10.3 Atomic creation

Create domain record, audit event, and outbox event in the same transaction.

### 10.4 Worker package

```text
backend/app/events/types.py
backend/app/events/outbox.py
backend/app/events/handlers.py
backend/app/workers/runner.py
backend/app/workers/locks.py
```

Worker loop:

1. select available unprocessed rows using PostgreSQL `FOR UPDATE SKIP LOCKED`
2. claim bounded batch
3. commit claim
4. execute handler with timeout
5. mark processed on success
6. increment attempts and schedule exponential backoff on failure
7. move to dead letter after limit
8. emit metrics and correlation ID

### 10.5 Local Compose worker

Add:

```yaml
worker:
  build: ./backend
  command: ["python", "-m", "app.workers.runner"]
  environment: *same-safe-backend-settings
  depends_on:
    postgres:
      condition: service_healthy
```

Do not copy YAML anchors if they reduce readability for the learner; explicit variables are acceptable.

### 10.6 Azure

Add a separate internal Container App using the backend image and worker command. Configure min replicas based on latency/cost requirements. Later use KEDA/Service Bus only when needed.

### 10.7 Tests

- event written in same transaction
- rollback removes event
- two workers do not process same event
- retry and backoff
- poison event moves to dead letter
- handler idempotency
- tenant context included

## 11. Workstream 2.7 - Notifications and email channel

### 11.1 Provider abstraction

```text
NotificationProvider
├── ConsoleNotificationProvider (local)
└── AzureCommunicationServicesEmailProvider (Azure default proposal)
```

An alternative email provider requires an ADR.

### 11.2 Tables

```text
notification_templates
notification_preferences
notification_events
notification_deliveries
inbound_email_messages
email_thread_mappings
```

Delivery states:

```text
PENDING -> SENDING -> SENT
                  -> RETRY_SCHEDULED
                  -> FAILED
```

### 11.3 Events

- request created
- assigned
- public comment added
- status changed
- SLA warning/breach
- approval requested
- resolved
- invitation created

### 11.4 Outbound email implementation

1. render subject/body from versioned template
2. apply tenant branding
3. enforce recipient preferences and security policy
4. create delivery record
5. send through provider outside domain transaction
6. store provider message ID and safe error
7. retry transient failures

Never include internal notes in customer email.

### 11.5 Inbound email implementation

Perform after outbound is stable:

1. receive provider webhook
2. verify signature
3. store raw message securely for short retention or parse and discard according to policy
4. deduplicate provider message ID
5. resolve thread token/request key
6. validate sender is allowed participant
7. scan attachments
8. add public comment or create request based on channel policy
9. audit result

### 11.6 Azure portal GUI

For Azure Communication Services Email or approved provider:

1. Create/configure the communication resource.
2. Configure an email domain according to provider instructions.
3. Complete DNS verification.
4. Grant the Serviqora managed identity required access or store approved connection information in Key Vault.
5. Add non-secret provider configuration to Container App environment variables.
6. Send only to controlled test addresses in dev.
7. Review delivery logs and quotas.

### 11.7 Frontend

Settings pages:

- notification templates
- user preferences
- email channel configuration status
- delivery log for administrators

### 11.8 Tests

- customer email excludes internal notes
- template injection is escaped
- webhook signature required
- duplicate inbound email is idempotent
- unauthorized sender cannot update request
- transient provider failure retries
- permanent failure is visible

## 12. Workstream 2.8 - Satisfaction and reporting

### 12.1 Satisfaction

Tables:

```text
satisfaction_surveys
satisfaction_responses
```

Rules:

- one active response per survey token
- token is random and stored hashed
- survey maps to request and organization
- configurable expiry
- optional comment
- privacy and reporting thresholds

### 12.2 Reporting architecture

Start with PostgreSQL read queries/materialized views, not a separate warehouse.

Metrics:

- created/resolved count
- backlog
- ageing buckets
- first response
- resolution time
- SLA met/breached
- reopen rate
- assignment group load
- satisfaction

### 12.3 API/UI

```text
GET /api/v1/reports/request-volume
GET /api/v1/reports/backlog
GET /api/v1/reports/sla
GET /api/v1/reports/agent-workload
GET /api/v1/reports/satisfaction
```

Dashboard controls:

- date range
- service project
- request type
- team/assignment group
- priority

Use a chart library through an approved dependency decision. Ensure text/table alternatives for accessibility.

### 12.4 Tests

- tenant-safe aggregation
- time-zone/date-boundary correctness
- no divide-by-zero
- suppressed small groups where privacy requires
- export authorization

## 13. Workstream 2.9 - Azure development deployment

The existing infrastructure is under `infrastructure/azure` and targets Azure Container Apps.

### 13.1 Verify Azure access

```powershell
az login
az account list -o table
az account set --subscription "<subscription-id-or-name>"
az account show -o table
```

Check providers:

```powershell
az provider register --namespace Microsoft.App
az provider register --namespace Microsoft.OperationalInsights
az provider register --namespace Microsoft.DBforPostgreSQL
az provider register --namespace Microsoft.ContainerRegistry
az provider register --namespace Microsoft.KeyVault
az provider register --namespace Microsoft.Storage
```

### 13.2 Build Bicep

```powershell
az bicep build --file infrastructure/azure/bootstrap.bicep
az bicep build --file infrastructure/azure/workload.bicep
```

### 13.3 Set secure variables in the current PowerShell process

```powershell
$env:ENVIRONMENT_NAME = "dev"
$env:LOCATION = "centralindia"
$env:RESOURCE_GROUP = "rg-serviqora-dev"
$env:PREFIX = "serviqora"
$env:POSTGRES_ADMIN_PASSWORD = py -3.12 -c "import secrets; print(secrets.token_urlsafe(24))"
$env:APPLICATION_SECRET_KEY = py -3.12 -c "import secrets; print(secrets.token_urlsafe(48))"
$env:DEPLOYER_PRINCIPAL_ID = az ad signed-in-user show --query id -o tsv
```

Do not paste values into documentation, source control, or chat.

### 13.4 Deploy through PowerShell

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\infrastructure\azure\scripts\deploy.ps1
```

The script creates the resource group, platform resources, Key Vault secrets, ACR builds, Container Apps, and migration Job.

### 13.5 Azure portal GUI verification

#### Resource group

1. Sign in to Azure portal.
2. Search **Resource groups**.
3. Open `rg-serviqora-dev`.
4. Select **Deployments**.
5. Confirm bootstrap and workload deployments succeeded.
6. Review operation details for warnings.

#### Container Registry

1. Open the ACR resource.
2. Select **Services > Repositories**.
3. Confirm backend and frontend repositories and tags.
4. Confirm admin user is disabled unless explicitly needed.

#### PostgreSQL

1. Open PostgreSQL Flexible Server.
2. Select **Networking**.
3. Confirm the intended private connectivity model.
4. Select **Compute + storage** and confirm dev-sized SKU.
5. Select **Backups** and review retention.
6. Do not enable broad public access for convenience.

#### Key Vault

1. Open Key Vault.
2. Select **Access control (IAM)** and verify RBAC.
3. Select **Objects > Secrets**.
4. Confirm secret names exist; do not reveal values in screenshots.
5. Review soft delete and purge protection.

#### Container Apps

1. Open backend Container App.
2. Select **Revisions and replicas**.
3. Confirm a healthy active revision and replica.
4. Select **Containers** and inspect environment variable names and secret references.
5. Select **Ingress** and confirm backend is internal.
6. Open frontend Container App.
7. Confirm external HTTPS ingress and Application URL.
8. Open the URL.

#### Migration Job

1. Search **Container Apps Jobs**.
2. Open the migration job.
3. Select **Execution history**.
4. Confirm successful execution.
5. Review logs if failed.

#### Application Insights

1. Open Application Insights.
2. Select **Live Metrics** while generating local browser requests to the Azure URL.
3. Select **Failures** and **Performance**.
4. Confirm telemetry arrives.
5. Select **Logs** and query requests/exceptions according to the current schema.

### 13.6 GitHub OIDC deployment

In Azure, create a Microsoft Entra application or user-assigned identity and federated credential for the GitHub repository/environment. Grant least-privilege deployment access.

In GitHub GUI:

1. Repository **Settings > Environments**.
2. Create `dev`.
3. Add variables:
   - `AZURE_CLIENT_ID`
   - `AZURE_TENANT_ID`
   - `AZURE_SUBSCRIPTION_ID`
   - `AZURE_DEPLOYER_PRINCIPAL_ID`
4. Add secrets:
   - `POSTGRES_ADMIN_PASSWORD`
   - `APPLICATION_SECRET_KEY`
5. Add reviewer protection for higher environments.
6. Open **Actions > Deploy Serviqora to Azure**.
7. Select **Run workflow**.
8. Choose `dev` and region.
9. Inspect each step and Azure deployment.

Prefer OIDC; do not create a long-lived client secret for GitHub when federation is available.

## 14. Azure cost safety

Immediately create a budget:

1. Azure portal > **Cost Management + Billing**.
2. Select subscription or resource-group scope.
3. Select **Budgets > Add**.
4. Set a small dev budget and alert thresholds.
5. Add your email/action group.

Stop/delete unused dev resources. PostgreSQL and minimum replicas can continue accruing cost.

## 15. Complete Phase 2 validation

### Local

```powershell
podman compose up --build -d
podman compose ps
podman compose logs --tail 200 worker
```

### Backend

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
alembic upgrade head
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app
```

### Frontend

```powershell
Set-Location frontend
npm ci
npm run test
npm run lint
npm run build
```

### Browser E2E

Test:

- invite and activation
- team/assignment group
- attachment upload/download
- dynamic form versioning
- queue creation and bulk assignment
- SLA running/pause/breach
- notification delivery
- report filtering

### Azure

```powershell
az containerapp list -g rg-serviqora-dev -o table
az containerapp job execution list -g rg-serviqora-dev -n <migration-job-name> -o table
az monitor app-insights component show -g rg-serviqora-dev -a <app-insights-name>
```

## 16. Common failures

### Blob upload works locally but fails in Azure

- verify managed identity assignment
- verify Blob data-plane role
- verify container name
- verify network restrictions
- verify `DefaultAzureCredential` is used

### SLA due time is wrong

- inspect calendar timezone
- test daylight-saving/holiday rules
- verify pause/resume events
- confirm UI converts UTC only for display

### Worker repeats an email

- verify handler idempotency key
- verify provider message result is stored before retry window
- verify claim/lock transaction

### Azure backend cannot connect to PostgreSQL

- verify private DNS and VNet integration
- verify PostgreSQL hostname and SSL mode
- verify Key Vault database URL
- use Container App console/logs without printing credentials

### Container App revision is unhealthy

- inspect system and console logs
- validate probe paths and ports
- verify migration completed
- verify image tag exists in ACR
- verify managed identity can pull image and read secrets

## 17. Rollback

### Feature rollback

- disable feature flag or configuration where designed
- revert frontend/API change
- preserve schema until old code no longer needs new columns
- use forward compensating migration for data changes

### Azure revision rollback

1. Azure portal > Container App > **Revisions and replicas**.
2. Activate a known-good revision or shift traffic according to revision mode.
3. Verify health and telemetry.

CLI options depend on active revision mode; inspect current revision names before changing traffic.

### Dev environment cleanup

```powershell
az group delete --name rg-serviqora-dev --yes --no-wait
```

Only delete after exporting any lab evidence you need.

## 18. Definition of done

- [ ] Invitations and teams are secure and tenant scoped.
- [ ] Attachments use a storage abstraction and Azure Blob in Azure.
- [ ] Scan status and safe download policy exist.
- [ ] Dynamic forms are versioned and validated server-side.
- [ ] Configurable queues and controlled bulk actions work.
- [ ] Business-calendar response and resolution SLAs work.
- [ ] Transactional outbox and worker are durable and idempotent.
- [ ] Notification/email channels are audited and retryable.
- [ ] Reports and satisfaction are tenant safe.
- [ ] Local Compose includes worker and storage.
- [ ] Azure dev deployment succeeds.
- [ ] Managed identity and Key Vault are used.
- [ ] Application Insights receives telemetry.
- [ ] GitHub OIDC deployment works.
- [ ] Cost budget is configured.
- [ ] CI and browser E2E are green.

## 19. Official references

- Azure Container Apps portal: https://learn.microsoft.com/azure/container-apps/quickstart-portal
- Azure PostgreSQL private access: https://learn.microsoft.com/azure/postgresql/connectivity/quickstart-create-connect-server-vnet
- Azure Key Vault portal: https://learn.microsoft.com/azure/key-vault/general/quick-create-portal
- Bicep GitHub Actions: https://learn.microsoft.com/azure/azure-resource-manager/bicep/deploy-github-actions

## 42. Copilot/Claude execution prompt

```text
Implement one approved Phase 2 workstream only. Read the master sequence, this guide, implementation status matrix, dependency map, authorization matrix, test strategy, and current Request code. Start in Plan mode. Specify exact models, Alembic migration, services/policies, APIs, frontend pages/components, tenant rules, storage/worker/Azure impact, tests, telemetry, rollback, and acceptance criteria. Do not combine invitations, attachments, forms, queues, SLA, notifications, reporting, and Azure deployment into one unreviewed change. Add positive, negative, and cross-tenant tests. Run the relevant backend, frontend, container, and Azure validation and report actual results.
```

