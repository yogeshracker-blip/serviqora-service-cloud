# Serviqora implementation report

## 1. Purpose

This report records what the supplied repository supports today and prevents planned capabilities from being mistaken for completed implementation.

## 2. Architecture decision

The original Jira-style project/ticket seed was retained only where technically useful. React, FastAPI, SQLAlchemy, PostgreSQL, Docker, and the repository split were preserved, while the domain was redesigned around tenant-aware enterprise service management.

The primary production target is Microsoft Azure using Azure Container Apps. Kubernetes manifests are optional future AKS reference material.

## 3. Evidence-based current implementation

### Implemented foundation

- Serviqora branding and module portfolio.
- Organizations, memberships, and owner/administrator/agent/approver/customer roles.
- Owner/admin administration for existing accounts.
- Tenant-scoped service projects and request types.
- Customer portal, request submission/list/detail, and role-aware agent queue.
- Controlled workflow transitions and customer field restrictions.
- Public replies, private internal notes, customer-safe filtering, and audit history.
- Priority-based first-response targets and first-public-agent-response tracking.
- Transaction-safe request numbering with uniqueness constraints.
- Server-side refresh sessions, rotation, revocation, and reuse detection.
- Alembic schema migration, Docker Compose, Kubernetes reference baseline, CI workflow, and API tests.
- Azure Bicep baseline for Container Apps, PostgreSQL, ACR, Key Vault, managed identity, Blob Storage, Log Analytics, Application Insights, VNet, private DNS, and migration job.

### Validation reported in the supplied baseline

- 14 backend tests passed in the original isolated validation environment.
- Python compilation/import, SQLAlchemy mapping, OpenAPI generation, and offline migration generation succeeded.
- OpenAPI exposed 19 routes.
- 28 TypeScript/TSX source files passed syntax parsing.

### Validation boundary

The supplied report states that complete frontend dependency installation, ESLint, and Vite production build were not executed in the isolated environment because npm registry access was unavailable. Therefore Phase 0 must perform those checks on the developer workstation or CI before Phase 1 is considered closed.

## 4. Current phase assessment

| Phase | Name | Current position | Primary outcome |
|---:|---|---|---|
| 0 | Developer setup and baseline validation | **Immediate next action** | A reproducible workstation, clean Git baseline, green tests, and a working local application |
| 1 | Serviqora Request foundation | **Mostly implemented; must be fully validated and closed** | A secure multi-tenant request-management MVP |
| 2 | Serviqora Request production maturity | **Planned next product phase** | A production-capable service desk with teams, SLAs, email, attachments, search, approvals, and reporting |
| 3 | Core ITSM expansion | **Planned** | Incident, Problem, Change, and Service Catalog capabilities |
| 4 | Knowledge and Assets | **Planned** | Knowledge management, asset lifecycle, CMDB relationships, and service context |
| 5 | Automation, integrations, on-call, and Status | **Planned** | Event-driven operations, monitoring integrations, escalations, automation, and public status communication |
| 6 | Serviqora AI and AIOps | **Planned after governed operational data exists** | Safe AI assistance for triage, knowledge, correlation, analysis, and controlled remediation |
| 7 | Enterprise SaaS and commercial readiness | **Planned** | SSO, SCIM, billing, compliance, reliability, data governance, and enterprise operations |
| 8 | Optional Kubernetes/AKS evolution | **Decision-gated; not the default next phase** | Move selected workloads to AKS only when measurable requirements justify the additional platform complexity |

### Overall position

```text
Phase 0: must be completed on the developer workstation
Phase 1: implementation foundation exists; closure testing and hardening remain
Phase 2: next major product build
Phases 3-7: planned
Phase 8: optional, not scheduled by default
```

## 5. Implemented versus planned matrix

| Area | Implemented now | Partial foundation | Planned |
|---|---|---|---|
| Tenancy and roles | Organizations, memberships, primary roles | Deeper project permission model | Invitations, enterprise provisioning, SCIM |
| Authentication | Access/refresh sessions, rotation, revocation, reuse detection | Security hardening and operational controls | SSO, MFA integration, device/session administration |
| Request management | Basic service projects, request types, portal, queue, workflow, comments, audit | Simple response targets | Dynamic forms, attachments, email, search, approvals, full SLA engine, analytics |
| ITSM | — | Shared request/workflow concepts | Incident, Problem, Change, Catalog |
| Knowledge | — | Module/roadmap naming | Full authoring, search, deflection, analytics |
| Assets/CMDB | Blob resource exists only for future attachment work | Module/roadmap naming | Assets, CIs, imports, relationships, service mapping |
| Automation | Audit/event concepts | Architecture guidance | Rule engine, workers, integrations, retries, schedules |
| Alert/on-call/status | — | Azure observability baseline | Alert ingestion, correlation, on-call, public status |
| AI | — | Future Azure service options | Governed AI and AIOps features |
| Enterprise SaaS | Tenant model foundation | Azure deployment baseline | Billing, entitlements, compliance, data governance, enterprise operations |
| Kubernetes | Reference manifests | — | Optional AKS evaluation only |

## 6. Required next actions

### Immediate — Phase 0

- Run Docker Compose and critical user journeys.
- Run backend tests, Ruff, mypy, and migration checks.
- Run `npm ci`, lint, production build, and browser tests.
- Compile Bicep and validate deployment scripts.
- Confirm CI and source-control protections.

### Phase 1 closure

- Add PostgreSQL integration/concurrency tests.
- Add frontend and Playwright tests.
- Standardize API errors and list limits/pagination.
- Add seed/demo workflow.
- Complete accessibility and authorization review.

### Next product phase

Proceed to Phase 2 Request production maturity, starting with people/teams, attachments, search/queues, SLA engine, email, approvals, and reporting in small reviewed branches.

## 7. Known boundaries

This release is a runnable service-management MVP foundation, not feature parity with mature commercial ITSM platforms. It includes elapsed-hour response targets rather than a complete business-calendar-aware SLA engine. It does not yet implement the advanced modules listed in later phases.

## 8. Security reminders

- Recheck all organization filters whenever a new table, query, cache, object, event, or search index is added.
- Add negative authorization tests for every action.
- Keep internal notes, secrets, and privileged fields out of customer responses and telemetry.
- Rotate any secret that was ever committed.
- Use managed identity and Key Vault in Azure.

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
