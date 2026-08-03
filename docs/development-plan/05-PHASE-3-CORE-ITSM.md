# Phase 3 - Core ITSM: Incident, Problem, Change, and Service Catalog

## 1. Objective

Expand Serviqora from a production-mature request desk into a linked ITSM platform. Implement a shared work-item kernel, services, Incident, Problem, Change, approvals, fulfilment tasks, and Service Catalog without breaking existing Serviqora Request APIs.

## 2. Prerequisite gate

Phase 2 must be complete:

- attachments and dynamic forms are stable
- worker/outbox is operational
- notifications work
- business-calendar SLA engine works
- Azure dev environment is healthy
- end-to-end Request tests pass

## 3. Implementation order

```text
3.0 Shared work-item and service kernel
3A  Serviqora Incident and major incidents
3B  Problem management and known errors
3C  Serviqora Change and approvals
3D  Service Catalog and fulfilment orchestration
```

Do not build Change before services, work-item links, approvals, and audit foundations exist.

## 4. Architectural decision before coding

Create `docs/adr/0008-shared-work-item-kernel.md`.

Recommended decision:

- Add a `work_items` table for common operational record fields.
- Keep `service_requests` as a one-to-one extension during migration.
- Add Incident, Problem, and Change extension tables.
- Use shared comments, attachments, links, timeline, audit, participants, and tasks.
- Preserve current Request API routes while services resolve the underlying work item.

Alternative separate duplicated tables require explicit rejection reasons because they increase authorization, search, timeline, and reporting complexity.

## 5. Branch sequence

```powershell
git switch main
git pull
git switch -c feat/phase-3-work-item-kernel
```

Recommended later branches:

```text
feat/phase-3-incident
feat/phase-3-problem
feat/phase-3-change
feat/phase-3-service-catalog
```

## 6. Phase 3.0 - Shared work-item kernel

### 6.1 New packages

```text
backend/app/work_items/
├── models.py
├── schemas.py
├── repository.py
├── service.py
├── policies.py
├── timeline.py
└── links.py

backend/app/services_catalog/
├── models.py
├── schemas.py
├── service.py
└── policies.py
```

Use the repository's existing style where practical; do not create a second dependency-injection framework.

### 6.2 Common work-item table

Recommended fields:

```text
work_items
- id
- organization_id
- record_type (REQUEST, INCIDENT, PROBLEM, CHANGE, FULFILMENT_TASK)
- key
- sequence_number
- summary
- description
- status_key
- priority_key
- reporter_id nullable
- owner_id nullable
- assignment_group_id nullable
- service_id nullable
- due_at nullable
- resolved_at nullable
- closed_at nullable
- custom_fields JSON
- is_deleted
- created_at
- updated_at
```

Constraints:

- unique organization/key
- organization indexes for status, priority, service, owner, and timestamps
- record type allow-list

Keep module-specific fields in extension tables rather than turning `custom_fields` into the entire domain model.

### 6.3 Services model

Create:

```text
services
- id
- organization_id
- name
- description
- service_type
- owner_team_id nullable
- criticality
- status
- support_hours_calendar_id nullable
- parent_service_id nullable

service_relationships
- source_service_id
- target_service_id
- relationship_type
```

Initial service types:

- business service
- application service
- technical service
- infrastructure service

### 6.4 Shared related tables

```text
work_item_comments
work_item_participants
work_item_links
work_item_tasks
work_item_timeline_events
work_item_watchers
```

Link types:

```text
RELATES_TO
BLOCKS
IS_BLOCKED_BY
CAUSES
CAUSED_BY
DUPLICATES
IS_DUPLICATED_BY
IMPLEMENTS
IMPLEMENTED_BY
```

### 6.5 Safe migration sequence from ServiceRequest

Do not rewrite all data in one destructive migration.

#### Release A - Additive schema

1. Create `work_items` and related tables.
2. Add nullable `work_item_id` to `service_requests`.
3. Keep existing request columns and behavior.
4. Deploy migration.

```powershell
Set-Location backend
alembic revision --autogenerate -m "add shared work item kernel"
alembic upgrade head
```

#### Release B - Backfill

Create a one-time idempotent backfill command:

```text
backend/app/commands/backfill_request_work_items.py
```

Run:

```powershell
python -m app.commands.backfill_request_work_items --batch-size 500 --dry-run
python -m app.commands.backfill_request_work_items --batch-size 500
```

Verify counts and keys.

#### Release C - Dual write/read

- Request creation writes `work_items` and `service_requests` in one transaction.
- Request reads use work-item common fields with fallback during migration.
- Comments/attachments can be dual-written while backfill proceeds.

#### Release D - Enforce

1. Verify all requests have `work_item_id`.
2. Add unique and non-null constraint.
3. Cut over shared search/timeline.
4. Keep deprecated columns temporarily for rollback.

#### Release E - Remove deprecated fields

Only after at least one stable release and backup verification.

### 6.6 Generic authorization

Create operation policies for:

```text
work_item.view
work_item.update
work_item.assign
work_item.transition
work_item.comment_public
work_item.comment_internal
work_item.link
work_item.create_task
work_item.view_timeline
```

Module policy may further restrict generic permission.

### 6.7 Shared frontend

Create:

```text
frontend/src/features/work-items/
├── WorkItemHeader.tsx
├── WorkItemDetails.tsx
├── WorkItemTimeline.tsx
├── WorkItemComments.tsx
├── WorkItemLinks.tsx
├── WorkItemParticipants.tsx
└── WorkItemTasks.tsx
```

Refactor Request detail to consume shared components without changing its route.

### 6.8 Kernel tests

- Request backfill count and integrity
- dual write atomicity
- no duplicate key
- shared timeline excludes internal items for customers
- work-item link tenant safety
- service relationship cycle policy
- deprecated-field fallback

## 7. Phase 3A - Serviqora Incident

### 7.1 Incident table

```text
incidents
- work_item_id primary key/foreign key
- impact (LOW, MEDIUM, HIGH, EXTENSIVE)
- urgency (LOW, MEDIUM, HIGH, CRITICAL)
- major_incident_state
- incident_commander_id nullable
- detected_at nullable
- acknowledged_at nullable
- mitigated_at nullable
- outage_start_at nullable
- outage_end_at nullable
- root_cause_summary nullable
- resolution_code nullable
```

### 7.2 Priority matrix

Create configurable matrix:

```text
priority_matrices
priority_matrix_entries
```

Inputs: impact + urgency. Output: priority and optional target policy.

Do not let the browser calculate authoritative priority.

### 7.3 Workflow

Default:

```text
NEW -> TRIAGED -> ASSIGNED -> INVESTIGATING -> MITIGATED -> RESOLVED -> CLOSED
```

Additional transitions:

- reopen resolved
- cancel invalid/duplicate
- declare major incident

Persist workflow definition or use the configurable workflow engine introduced here. Avoid adding another hard-coded enum for every future workflow.

### 7.4 Major incident tables

```text
major_incident_details
- incident_id
- declared_at
- declared_by_id
- commander_id
- communications_lead_id nullable
- technical_lead_id nullable
- severity
- bridge_url nullable
- stakeholder_group configuration

incident_updates
- incident_id
- update_type
- audience
- message
- created_by_id
- published_at
```

### 7.5 API

```text
POST   /api/v1/incidents
GET    /api/v1/incidents
GET    /api/v1/incidents/{id}
PATCH  /api/v1/incidents/{id}
POST   /api/v1/incidents/{id}/transitions
POST   /api/v1/incidents/{id}/declare-major
POST   /api/v1/incidents/{id}/updates
POST   /api/v1/incidents/{id}/link-request
POST   /api/v1/incidents/{id}/create-problem
```

### 7.6 Frontend

```text
frontend/src/pages/incidents/IncidentListPage.tsx
frontend/src/pages/incidents/IncidentCreatePage.tsx
frontend/src/pages/incidents/IncidentDetailPage.tsx
frontend/src/pages/incidents/MajorIncidentPage.tsx
frontend/src/features/incidents/
```

### 7.7 GUI acceptance

1. Agent selects **Incidents > Create incident**.
2. Selects affected service.
3. Sets impact and urgency.
4. System calculates priority.
5. Incident appears in queue.
6. Agent assigns group and starts investigation.
7. Agent links customer requests.
8. Authorized manager declares major incident.
9. Incident commander and communications roles are assigned.
10. Stakeholder update is published.
11. Incident is mitigated and resolved.
12. Post-incident review is created.

### 7.8 Major incident notifications

Use outbox/worker to notify configured stakeholder audiences. Every update must have audience classification:

- internal technical
- internal business
- affected customers
- public Status update later

### 7.9 Tests

- priority matrix server-side
- customer cannot declare major incident
- cross-tenant service/incident link denied
- linked request visibility remains independent
- major update audience rules
- incident workflow conditions
- notification idempotency

## 8. Phase 3B - Problem management

### 8.1 Tables

```text
problems
- work_item_id
- problem_state
- investigation_owner_id
- root_cause_method
- root_cause_details
- workaround
- business_impact
- target_resolution_at

known_errors
- id
- organization_id
- problem_id
- title
- symptoms
- root_cause
- workaround
- status
- published_to_agents
- published_to_customers

corrective_actions
- id
- problem_id
- owner_id
- action
- due_at
- status
- verification_evidence
```

### 8.2 Workflow

```text
NEW -> UNDER_INVESTIGATION -> ROOT_CAUSE_IDENTIFIED -> KNOWN_ERROR -> RESOLVED -> CLOSED
```

Allow problem closure only when required corrective actions meet policy or an approved exception exists.

### 8.3 API/UI

```text
POST/GET/PATCH problems
link/unlink incidents
create/update known error
create/update corrective actions
```

Frontend:

```text
frontend/src/pages/problems/
frontend/src/features/problems/
```

### 8.4 GUI acceptance

1. Problem manager selects recurring incidents.
2. Creates problem.
3. Adds investigation timeline.
4. Documents workaround.
5. Publishes known error to agents.
6. Links corrective action or Change.
7. Records root cause.
8. Resolves and verifies recurrence reduction.

### 8.5 Tests

- incident links tenant safe
- known error customer visibility controlled
- corrective action ownership and due dates
- problem cannot close under configured unresolved-action policy
- search returns only approved known errors to customer portal

## 9. Phase 3C - Serviqora Change

### 9.1 Change types

- Standard: pre-authorized template with strict eligibility
- Normal: risk assessment and approval/CAB path
- Emergency: expedited approval and mandatory retrospective review

### 9.2 Tables

```text
changes
- work_item_id
- change_type
- risk_score
- risk_level
- planned_start_at
- planned_end_at
- actual_start_at
- actual_end_at
- implementation_plan
- validation_plan
- rollback_plan
- test_evidence
- result
- failure_reason
- emergency_reason nullable

change_risk_answers
change_windows
change_conflicts
change_approvals
cab_meetings
cab_agenda_items
post_implementation_reviews
standard_change_templates
```

### 9.3 Risk engine

Start with a transparent rules-based score:

- service criticality
- number of affected services/assets
- customer impact
- implementation duration
- rollback complexity
- recent failed changes
- test evidence
- emergency flag

Store input answers, calculated score, rule version, and override reason.

### 9.4 Approval engine

Create generic approvals:

```text
approval_requests
- organization_id
- work_item_id
- stage_key
- approver_type
- approver_id/team_id
- decision
- decided_at
- comment
- due_at
```

Rules:

- approver cannot approve after request is cancelled/superseded
- requester self-approval follows explicit policy
- decision is immutable; correction creates a new approval event
- all approval transitions audited

### 9.5 Workflow examples

Normal:

```text
DRAFT -> ASSESSMENT -> APPROVAL -> SCHEDULED -> IMPLEMENTING -> VALIDATING -> COMPLETED -> CLOSED
```

Failure path:

```text
IMPLEMENTING -> ROLLING_BACK -> FAILED -> REVIEW
```

Emergency:

```text
DRAFT -> EMERGENCY_APPROVAL -> IMPLEMENTING -> VALIDATING -> COMPLETED -> MANDATORY_REVIEW -> CLOSED
```

### 9.6 Conflict detection

Check overlapping planned windows for:

- same service
- related service
- same asset/configuration item after Phase 4
- exclusive maintenance window
- organization freeze period

Initial algorithm can be synchronous for one change; move large recalculation to worker.

### 9.7 API/UI

```text
POST/GET/PATCH changes
calculate risk
request approval
record decision
schedule
start implementation
complete validation
start rollback
complete PIR
calendar endpoint
```

Frontend:

```text
frontend/src/pages/changes/ChangeListPage.tsx
frontend/src/pages/changes/ChangeCreatePage.tsx
frontend/src/pages/changes/ChangeDetailPage.tsx
frontend/src/pages/changes/ChangeCalendarPage.tsx
frontend/src/features/approvals/
```

### 9.8 GUI acceptance

1. Change requester chooses type.
2. Selects affected service.
3. Completes risk questionnaire.
4. Adds implementation, validation, and rollback plans.
5. System calculates risk.
6. Approval is requested.
7. Approver reviews and decides.
8. Scheduler selects maintenance window.
9. Conflict warning is displayed.
10. Implementer starts change.
11. Records evidence and result.
12. Failed path demonstrates rollback.
13. PIR is completed.

### 9.9 Tests

- risk rule versioning
- approval authorization and immutability
- no implementation before required approval
- standard template eligibility
- emergency retrospective required
- conflict detection timezone correctness
- change links to incident/problem/service

## 10. Phase 3D - Service Catalog and fulfilment

### 10.1 Tables

```text
catalogs
catalog_categories
catalog_items
catalog_item_versions
catalog_item_entitlements
catalog_item_pricing
fulfilment_plans
fulfilment_task_templates
fulfilment_tasks
```

A catalog item references a published dynamic form version and a fulfilment plan.

### 10.2 Catalog item examples

- request a laptop
- join distribution group
- request Azure subscription access
- request virtual machine
- request database restore
- request software installation
- employee onboarding
- customer access request

### 10.3 Entitlements

Control visibility by:

- organization role
- team
- verified domain
- user attribute
- service project
- customer organization later

Entitlement must be evaluated server-side before returning item details or accepting submission.

### 10.4 Fulfilment plan

A plan contains ordered/parallel tasks:

```text
Manager approval
-> Security approval
-> Provision account
-> Validate access
-> Notify requester
```

Task types:

- manual
- approval
- automation action
- external webhook
- wait/timer

Automation action execution is implemented fully in Phase 5; Phase 3 supports manual/approval tasks and a placeholder interface without claiming automated fulfilment.

### 10.5 API/UI

```text
GET    /api/v1/catalog
GET    /api/v1/catalog/items/{id}
POST   /api/v1/catalog/items/{id}/request
admin CRUD/version/publish routes
fulfilment task list/update routes
```

Frontend:

```text
frontend/src/pages/catalog/CatalogHomePage.tsx
frontend/src/pages/catalog/CatalogItemPage.tsx
frontend/src/pages/catalog/CatalogAdminPage.tsx
frontend/src/pages/fulfilment/FulfilmentQueuePage.tsx
```

### 10.6 GUI acceptance

1. Admin creates category.
2. Creates item and attaches form.
3. Defines entitlement.
4. Defines fulfilment tasks and approval.
5. Publishes version.
6. Eligible customer sees item.
7. Ineligible user does not receive it in API results.
8. Customer submits request.
9. Fulfilment tasks are generated.
10. Approver approves.
11. Agent completes tasks.
12. Request resolves after completion policy.

### 10.7 Tests

- unpublished item invisible
- entitlement enforced server-side
- historical version preserved
- task generation idempotent
- request cannot resolve before mandatory task completion
- approvals and notifications work

## 11. Shared search and navigation

After modules exist, add unified search:

```text
GET /api/v1/search?q=&types=REQUEST,INCIDENT,PROBLEM,CHANGE
```

Rules:

1. apply tenant scope
2. apply module authorization
3. return minimal safe result
4. paginate
5. highlight safely

Frontend global navigation adds:

- Requests
- Incidents
- Problems
- Changes
- Catalog

Role-aware visibility is not a replacement for backend authorization.

## 12. Shared reporting

Add operational dashboards:

- incident volume and MTTA/MTTR
- major incident count
- recurring incidents/problems
- known-error usage
- change success/failure/emergency rate
- change-related incidents
- catalog request volume and fulfilment time

All calculations require documented definitions.

## 13. Local implementation commands

For each subphase:

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
alembic revision --autogenerate -m "<subphase migration>"
alembic upgrade head
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app

Set-Location ..\frontend
npm ci
npm run test
npm run lint
npm run build
```

Rebuild containers:

```powershell
Set-Location <repository-root>
podman compose up --build -d
podman compose logs --tail 200 backend
podman compose logs --tail 200 worker
```

## 14. Azure changes

Update Bicep only when new runtime settings/resources are required. Most Phase 3 modules remain in the same backend/frontend/worker architecture.

Potential changes:

- worker scale and resources
- notification configuration
- additional Key Vault secrets
- database SKU/storage based on measured load
- Application Insights alerts

Do not create one Container App per module; they are modular-monolith packages until an extraction ADR is approved.

### Azure portal verification

1. Container Apps > worker > metrics: confirm outbox processing.
2. Application Insights > failures: inspect module route exceptions.
3. PostgreSQL > metrics: review CPU, connections, storage, and slow queries.
4. Log Analytics: query incidents/change audit events using safe telemetry dimensions.
5. Cost Management: compare before/after monthly run rate.

## 15. End-to-end test suite

Create separate Playwright specs:

```text
incident-lifecycle.spec.ts
major-incident.spec.ts
problem-known-error.spec.ts
normal-change.spec.ts
emergency-change.spec.ts
catalog-fulfilment.spec.ts
cross-module-links.spec.ts
```

A cross-module scenario:

```text
Monitoring-created incident
-> linked customer requests
-> major incident updates
-> problem created
-> known error/workaround published
-> normal change approved and implemented
-> incident resolved
-> PIR and problem corrective action completed
```

## 16. Common failures

### Existing Request API breaks after work-item migration

- verify dual-read compatibility
- compare old/new serialization
- run contract tests
- keep deprecated columns until cutover proves stable

### Work-item link leaks another tenant

Both source and target must independently resolve under the same organization and current-user authorization before a link is created or returned.

### Change calendar displays wrong date

Persist UTC; store organization/calendar timezone; send ISO-8601 with offsets; convert for display only.

### Approval executes twice

Use unique constraints/idempotency keys on stage/approver/decision lifecycle and immutable decision records.

### Catalog item visible but submission forbidden

Use the same entitlement service for list, detail, and create. Add consistency tests.

## 17. Rollback strategy

### Shared kernel

Use additive, dual-write migration. Roll back application reads to legacy fields while retaining new tables. Do not drop old columns until the rollback window closes.

### Module feature

Use feature flags per organization/module when needed. Disable route/navigation and preserve data rather than dropping tables.

### Workflow/risk policy

Version definitions. Roll back by activating the prior version; never rewrite historical decisions.

## 18. Definition of done

- [ ] Shared work-item kernel is migrated without breaking Request.
- [ ] Services and relationships exist.
- [ ] Incident and major incident lifecycle works.
- [ ] Problem and known-error lifecycle works.
- [ ] Change types, risk, approvals, calendar, conflict, rollback, and PIR work.
- [ ] Catalog entitlements, versioned items, approvals, and fulfilment tasks work.
- [ ] Cross-module links are tenant safe.
- [ ] Shared timeline/comments/attachments obey privacy.
- [ ] Unified search is authorization safe.
- [ ] Module dashboards have documented definitions.
- [ ] Local and Azure worker behavior is healthy.
- [ ] All module E2E tests pass.
- [ ] Existing Request compatibility tests pass.
- [ ] Implementation status and API documents are updated.

## 38. Copilot/Claude execution prompt

```text
Implement only the approved Phase 3 subphase: Incident, Problem, Change, or Service Catalog. Do not build all practices together. First review the shared work-item kernel decision, current Request model, workflow, comments, attachments, audit, SLA, service, and asset dependencies. Produce a plan for schema, migration, lifecycle/workflow, APIs, role matrix, pages, record linking, notifications, reports, tests, telemetry, and rollback. Reuse shared capabilities without forcing all practices into one oversized table. Add cross-tenant and invalid-transition tests. Mark the subphase implemented only after API, UI, tests, operational evidence, and documentation pass the definition of done.
```

