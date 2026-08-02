# Complete Serviqora Service Cloud development roadmap

## 1. How to use this document

This is the master programme document. Use it before asking Copilot/Claude to implement a feature, before starting a sprint, and before declaring a phase complete.

For every phase it explains:

- What it means in layman language.
- Why it is needed.
- What is already implemented.
- Frontend, backend, database, Azure, security, testing, and documentation work.
- Dependencies and completion criteria.
- Suggested branch/task sequence.
- Learning and interview value.

## 2. Current position

The supplied project has a **Serviqora Request MVP foundation** and an **Azure Container Apps infrastructure baseline**. Immediate work is Phase 0 validation and Phase 1 closure. Phase 2 is the next product phase. AKS is optional Phase 8.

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

## 3. Status and sequencing rules

- Do not skip a phase dependency merely because an AI coding agent can generate code quickly.
- Do not mark a feature implemented until its user journey, authorization, migration, tests, telemetry, and documentation are complete.
- Do not add advanced Azure services until a workload needs them.
- Do not create microservices or AKS clusters for portfolio appearance alone.
- Every phase produces demonstrable user value plus engineering and operational evidence.

# Phase 0 — Developer setup and baseline validation

## Layman explanation

Prepare and inspect the workshop before manufacturing the product. A broken local environment creates false bugs, inconsistent AI changes, and unsafe deployments.

## Why this phase is required

The supplied implementation report records backend validation but not a complete network-enabled frontend install/lint/build. Phase 0 establishes a trusted baseline before feature work.

## Current state

- Docker, CI, development instructions, backend tests, and infrastructure files exist.
- Workstation-specific validation must still be performed.

## Frontend work

- Install exact dependencies with `npm ci`.
- Run lint, type/build, and local Vite development server.
- Run integrated Docker/Nginx frontend.
- Test registration, login, navigation, request portal, queue, detail, comments, and logout.
- Check role-aware controls, responsive layout, keyboard use, and error messages.

## Backend work

- Create/activate Python environment and install development dependencies.
- Run tests, Ruff, mypy, OpenAPI generation, and health checks.
- Run migrations against PostgreSQL.
- Validate refresh rotation, replay behavior, tenant scope, workflow authorization, and internal-note privacy.

## Database work

- Start PostgreSQL through Compose.
- Apply Alembic from an empty database.
- Confirm upgrade consistency and non-destructive rollback expectations.
- Add/execute real PostgreSQL integration smoke tests.

## Azure/infrastructure work

- Compile Bicep.
- Run Azure `what-if` against a development resource group.
- Validate shell/PowerShell scripts and CI OIDC assumptions.
- Do not deploy production.

## Security work

- Scan for secrets and generated files.
- Verify `.gitignore` and environment examples.
- Confirm customer role cannot access internal data.
- Confirm no logs expose tokens or secrets.

## Testing work

- Backend test suite.
- PostgreSQL integration smoke.
- Frontend lint/build.
- Manual browser checklist.
- CI run.

## Documentation work

- Correct any setup command that fails.
- Record OS-specific notes and known limitations.

## Suggested Git/Copilot sequence

```text
chore/local-baseline
-> test/postgres-integration
-> test/frontend-smoke
-> fix/<one-baseline-defect-per-branch>
```

Use Plan mode first. Ask Claude to inspect and run checks before editing. Reject broad dependency upgrades.

## Completion criteria

- A clean clone starts successfully.
- All baseline validation commands pass or remaining exceptions are explicitly documented and approved.
- Critical browser journeys pass.
- CI is green and main remains protected.

## What you learn

Git, Docker Compose, Python/Node environments, CI, troubleshooting, logs, health checks, and validation discipline.

## Interview/portfolio value

Shows that you can establish and support a reliable engineering baseline rather than only generate features.

# Phase 1 — Serviqora Request foundation

## Layman explanation

Create the core help-desk process: customers ask for help; authorized agents work the request; the system records what happened.

## Why this phase is required

Every later ITSM module depends on identity, tenancy, authorization, workflows, comments, audit, and reliable database behavior.

## Current state

Mostly implemented in the supplied project. It requires closure testing and selected hardening—not a rewrite.

## Frontend work

- Customer portal and request type selection.
- Agent dashboard/queue and request detail.
- Public replies versus internal notes.
- Service-project and member administration.
- Role-aware navigation and controls.
- Standardized errors, loading, empty states, and accessibility checks.

## Backend work

- Organization-scoped APIs and policies.
- Service projects, request types, requests, workflow transitions, comments, audit, and sessions.
- Consistent error model and bounded/paginated list behavior.

## Database work

- Organization, membership, project, request type, request, comment, session, and audit schema.
- Tenant-scoped uniqueness and transaction-safe request counters.
- Initial Alembic migration and PostgreSQL tests.

## Azure work

- Container Apps web/API, migration job, ACR, PostgreSQL, Key Vault, identity, Storage foundation, logs, traces, VNet/private DNS.

## Security work

- Negative tenant and role tests.
- Session revocation/replay checks.
- Customer-safe responses and internal-note privacy.
- Field/transition authorization.

## Testing work

- Existing API tests plus PostgreSQL concurrency, frontend component, and Playwright critical-flow tests.

## Documentation work

- Current API contract, role matrix, local/Azure startup, and MVP limitation statement.

## Suggested branches

```text
test/request-tenant-isolation
test/session-rotation-postgres
test/playwright-request-journey
fix/api-error-contract
feat/demo-seed
```

## Completion criteria

An owner can configure a service project, a customer can submit and follow a request, an agent can work and resolve it, and all privacy/authorization tests pass.

## What you learn

Multi-tenancy, RBAC, sessions, database transactions, APIs, React state, migrations, and Azure container deployment.

## Interview/portfolio value

A strong end-to-end cloud application foundation with real support/operations relevance.

# Phase 2 — Serviqora Request production maturity

## Layman explanation

Add the capabilities a real support centre needs to operate every day at scale.

## Dependencies

Phases 0 and 1 closed.

## Frontend work

- Invitation and member lifecycle screens.
- Teams, assignment groups, workload, configurable queues, saved filters, bulk actions.
- Dynamic request forms, custom fields, attachments, participants, links, and child tasks.
- SLA indicators, breach warnings, approvals, notification preferences, satisfaction, and reports.

## Backend work

- Invitation/password-reset flows.
- Team/permission/assignment services.
- Attachment service with storage abstraction.
- Search, pagination, queue query language, and bulk-operation safety.
- SLA calculation engine and calendar service.
- Email ingress/egress, templates, thread correlation, retries, and delivery state.
- Approval and fulfilment workflows.
- Reporting APIs.

## Database work

- Team, project membership, assignment rules, custom-field definitions/values, attachments, participants, links, SLA definitions/instances/events, business calendars, notifications, approvals, and satisfaction records.
- Indexes based on measured queue/search queries.

## Azure work

- Blob Storage application integration.
- Asynchronous worker/messaging pattern when required.
- Email/notification provider integration after ADR.
- Alerts, dashboards, availability tests, budgets, backup/restore drill, custom domain/TLS, and staged release controls.

## Security work

- File type/size validation, malware-scanning hook, secure download authorization.
- Email spoofing/thread ownership controls.
- Approval segregation and delegation rules.
- Bulk-action limits and audit.

## Testing work

- Real PostgreSQL suite, browser E2E, SLA clock tests, email/attachment integration tests, concurrency, performance smoke, backup/restore rehearsal.

## Documentation work

- SLA semantics, queue/filter language, email behavior, storage design, approval model, operational runbooks, and pilot guide.

## Suggested branch sequence

```text
feat/member-invitations
feat/agent-teams
feat/request-attachments
feat/custom-request-forms
feat/request-search-pagination
feat/configurable-queues
feat/sla-engine
feat/email-notifications
feat/email-ingestion
feat/request-approvals
feat/csat-analytics
```

## Completion criteria

A pilot service-desk team can operate securely with real SLAs, attachments, email, queues, approvals, and dashboards; restore and operational alerts are tested.

## What you learn

Production ITSM operations, async processing, object storage, SLA design, email integration, search, observability, and recovery.

## Interview/portfolio value

Demonstrates production-minded support/platform engineering beyond CRUD development.

# Phase 3 — Core ITSM expansion

## Layman explanation

Handle outages, recurring causes, controlled changes, and repeatable service offerings—not only individual support requests.

## Dependencies

Stable Request platform, teams, SLAs, notifications, approvals, and audit.

## Frontend work

- Incident and major-incident workspaces.
- Problem/known-error views.
- Change risk, approvals, calendar, plans, and review.
- Service catalog browsing and fulfilment views.

## Backend work

- Incident priority/impact/urgency and major-incident command.
- Problem/RCA/known-error/workaround domain.
- Change types, risk, approvals, plans, scheduling, conflicts, and review.
- Catalog definitions, eligibility, approvals, tasks, and orchestration.

## Database work

New linked records, histories, approvals, service relationships, timeline events, risk data, schedules, and fulfilment tasks.

## Azure work

Continue with Container Apps/PostgreSQL. Add durable event processing only where cross-module updates need it.

## Security work

Command/manager roles, change segregation of duties, approval integrity, confidential incident data, and complete audit.

## Testing work

Workflow matrices, conflict/risk rules, major-incident journeys, RCA linkages, approval negatives, and cross-module integration tests.

## Documentation work

Process guides, RACI, state machines, severity/priority model, change policy, catalog ownership, and runbooks.

## Suggested branch order

```text
feat/service-model
feat/incident-management
feat/major-incident
feat/problem-known-error
feat/change-management
feat/change-calendar-conflicts
feat/service-catalog
```

## Completion criteria

Production-like demonstrations show a monitoring/customer event becoming an incident, a recurring issue becoming a problem, an approved change being scheduled/executed/reviewed, and catalog work being fulfilled.

## What you learn

ITIL/ITSM process architecture, risk, approvals, incident command, RCA, service ownership, and cross-module modeling.

## Interview/portfolio value

Strong for senior cloud/infrastructure, architect, platform, DevOps, and service-management roles.

# Phase 4 — Knowledge and Assets

## Layman explanation

Give people trusted answers and show the business/technical things involved in service delivery.

## Dependencies

Stable ownership, permissions, search foundation, and ITSM records.

## Frontend work

- Article editor, review/publish, categories, feedback, search, and request suggestions.
- Asset/CI lists, detail, lifecycle, imports, relationships, and service maps.

## Backend work

- Knowledge versioning, workflow, permissions, indexing, feedback, and deflection metrics.
- Asset/CI schemas, imports, discovery adapters, reconciliation, relationship validation, ownership, and lifecycle.

## Database work

Article versions/taxonomy/feedback; asset classes/objects/attributes/relationships/import batches/reconciliation/data-quality results.

## Azure work

PostgreSQL and Blob Storage first. Add AI Search only if scale/semantic requirements justify it.

## Security work

Article audience permissions, restricted asset fields, import validation, data provenance, and tenant-safe indexes.

## Testing work

Versioning, permission, search, reconciliation, relationship, import, data-quality, and cross-module linkage tests.

## Documentation work

Knowledge governance, taxonomy, asset ownership, CMDB model, discovery/reconciliation, and data-quality standards.

## Suggested branches

```text
feat/knowledge-lifecycle
feat/knowledge-search-feedback
feat/asset-schema
feat/asset-import
feat/cmdb-relationships
feat/service-mapping
```

## Completion criteria

Agents can find governed knowledge and inspect reliable asset/service context linked to operational work.

## What you learn

Knowledge management, search, CMDB design, data governance, imports, reconciliation, and service mapping.

## Interview/portfolio value

Shows understanding of enterprise operations data, not only application tickets.

# Phase 5 — Automation, integrations, on-call, and Status

## Layman explanation

Connect Serviqora to monitoring and business systems, automate repetitive work, wake the right responder, and communicate service health.

## Dependencies

Stable event/audit model, services/assets, notification foundation, and operational runbooks.

## Frontend work

- Automation builder/history/failures.
- Integration and credential administration.
- Alert/event views, on-call schedules, escalation policies, and status-page administration.

## Backend work

- Durable outbox/workers.
- Webhook security, idempotency, retries, backoff, dead letters, and rate limits.
- Rule engine with triggers, conditions, actions, schedules, approval gates, and templates.
- Alert normalization, deduplication, correlation, suppression, and incident creation.
- On-call rotation/escalation/acknowledgement.
- Status components/incidents/maintenance/subscriptions.

## Database work

Outbox, jobs, executions, credentials metadata, integrations, alerts, correlations, schedules, rotations, escalations, status components, subscribers, and delivery records.

## Azure work

Service Bus/Event Grid and worker apps/jobs as justified; notification service; expanded Azure Monitor integrations; status edge/hosting design.

## Security work

Signed webhooks, scoped credentials, secret rotation, tenant-safe automation, action allowlists, execution limits, audit, and incident-notification privacy.

## Testing work

Retry/idempotency, failure recovery, duplicate alerts, escalation timing, notification delivery, automation sandbox, and status publication tests.

## Documentation work

Integration contracts, rule semantics, support matrix, on-call policy, status communication guide, and failure runbooks.

## Suggested branches

```text
feat/transactional-outbox
feat/integration-webhooks
feat/automation-engine
feat/alert-ingestion
feat/alert-correlation
feat/on-call
feat/status-pages
```

## Completion criteria

A real or simulated monitoring alert is safely ingested, correlated, escalated to on-call, creates/updates an incident, and publishes controlled status communication with complete audit.

## What you learn

Event-driven architecture, messaging, integrations, reliability, idempotency, on-call operations, and external communication.

## Interview/portfolio value

Strong SRE, DevOps, AIOps, cloud operations, and platform-engineering demonstration.

# Phase 6 — Serviqora AI and AIOps

## Layman explanation

Add an evidence-backed assistant that helps operators; do not let an opaque model silently control customers or production.

## Dependencies

Governed data, knowledge, assets/services, incident/change history, automation controls, observability, and AI policy.

## Frontend work

- Suggested classification/priority/assignment/response with evidence.
- Summaries and knowledge recommendations.
- Similar-record and correlation views.
- Human approval, feedback, explanation, and override controls.
- AI administration, evaluation, cost, and safety dashboards.

## Backend work

- Provider abstraction and model routing.
- Retrieval/grounding, prompt templates, redaction, policy checks, and audit.
- Offline/online evaluation, feedback capture, and fallback behavior.
- Recommendation APIs first; action APIs only with authorization and approval.

## Database work

AI interactions, evidence references, model/prompt versions, evaluations, feedback, approvals, safety events, and cost/usage records.

## Azure work

Approved Azure AI/Foundry/OpenAI and search/content-safety services; private access, identity, budgets, logs, and kill switches.

## Security work

Prompt injection defenses, data minimization, tenant isolation, confidential-data controls, model/vendor review, action allowlists, and human authorization.

## Testing work

Golden evaluation sets, adversarial tests, privacy/safety tests, latency/cost limits, drift monitoring, and action rollback.

## Documentation work

AI policy, model cards, evaluation thresholds, approved/prohibited use cases, incident process, and customer disclosures.

## Suggested branches

```text
feat/ai-governance-foundation
feat/ai-request-summarization
feat/ai-knowledge-suggestions
feat/ai-classification
feat/ai-incident-correlation
feat/ai-guarded-remediation
```

## Completion criteria

AI features meet predeclared quality, safety, privacy, evidence, human-control, and cost thresholds.

## What you learn

RAG/grounding, AI governance, evaluation, safety, observability, cost control, and human-in-the-loop design.

## Interview/portfolio value

Demonstrates responsible enterprise AI, not a superficial chatbot.

# Phase 7 — Enterprise SaaS and commercial readiness

## Layman explanation

Make Serviqora a product enterprises can securely buy, integrate, operate, audit, and receive support for.

## Dependencies

Stable core product, operations, telemetry, support process, and security programme.

## Frontend work

- Enterprise identity setup, tenant administration, plans/entitlements, usage, billing views, data export/deletion, compliance settings, and support tooling.

## Backend work

- SSO/SAML/OIDC and SCIM.
- Tenant provisioning/suspension/deletion.
- Entitlement and metering engine.
- Billing-provider integration.
- Data retention/export/deletion/residency controls.
- Administrative support/audit APIs.

## Database work

Subscriptions, entitlements, usage, invoices metadata, provisioning jobs, retention policies, exports, deletion workflows, legal/privacy records, and support audit.

## Azure work

Front Door/WAF, Defender for Cloud, Policy, production subscription boundaries, HA, DR, advanced monitoring, release approvals, access reviews, and multi-region ADR if required.

## Security/compliance work

Threat models, penetration testing, vulnerability operations, secure SDLC, supply-chain controls, privacy, incident response, SOC 2/ISO evidence, and customer assurance materials.

## Testing work

Load/capacity, chaos/failure, DR, backup/restore, tenant lifecycle, billing, identity, compliance, upgrade/rollback, and production game days.

## Documentation work

Enterprise architecture, security whitepaper, DPA/privacy, support policy, SLA/SLO, onboarding, billing, compliance, DR, and operations handbook.

## Suggested branches/programmes

```text
feat/entra-sso
feat/scim-provisioning
feat/tenant-lifecycle
feat/entitlements-metering
feat/billing-integration
security/compliance-controls
reliability/dr-program
infra/front-door-waf
```

## Completion criteria

A formal production-readiness and commercial-launch review passes across product, legal, finance, security, compliance, support, and reliability.

## What you learn

Enterprise IAM, SaaS architecture, billing, compliance, security governance, SRE, DR, and product operations.

## Interview/portfolio value

Demonstrates CTO/CIO/architect-level product and operating-model thinking.

# Phase 8 — Optional Kubernetes/AKS evolution

## Layman explanation

Replace managed container hosting with a more controllable but more operationally demanding platform only when justified.

## Dependencies

Measured Container Apps limitations, platform team, approved ADR, cost/staffing analysis, and mature operations.

## Possible workload candidates

- Specialized AI/GPU inference.
- Kubernetes-native operators.
- Complex service-mesh/network workloads.
- High-scale worker platforms with specific scheduling requirements.

## AKS platform work

- Landing zone, cluster/node pools, workload identity, ACR, ingress/TLS, GitOps, policy, secrets, network policy, autoscaling, disruption budgets, logs/traces/metrics, backup, upgrades, and DR.

## Migration sequence

- Proof of concept.
- One low-risk stateless workload.
- Comparative load/failure/cost/operability tests.
- Incremental adoption with rollback.
- Keep managed data/services unless separate decisions say otherwise.

## Completion criteria

AKS is adopted only if the proof shows a durable benefit that outweighs cost and operational complexity.

## What you learn

Kubernetes platform engineering, GitOps, workload identity, network/security policy, cluster operations, autoscaling, and reliability.

## Interview/portfolio value

Strong AKS/platform-engineering material when based on a real decision rather than unnecessary architecture.

# Cross-phase master checklist

For every phase verify:

- Product value and clear users.
- Layman and technical documentation.
- Data ownership and tenant scope.
- Authorization matrix and negative tests.
- Migrations and rollback approach.
- API/UI contracts.
- Observability and operational failure handling.
- Security/threat-model review.
- Cost and Azure service justification.
- Acceptance criteria and demonstration.
- Release notes and updated implementation report.

# Final programme sequence

```text
Phase 0  Validate the workshop
Phase 1  Close the Request MVP foundation
Phase 2  Make Request production-ready
Phase 3  Add core ITSM
Phase 4  Add Knowledge and Assets
Phase 5  Add Automation, alerts, on-call, and Status
Phase 6  Add governed AI/AIOps
Phase 7  Become enterprise/commercially ready
Phase 8  Consider AKS only when justified
```

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
