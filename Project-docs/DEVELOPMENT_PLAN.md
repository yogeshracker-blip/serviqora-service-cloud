# Serviqora Service Cloud development plan

## 1. Purpose

This plan is the engineering execution sequence for the complete Serviqora programme. It separates environment preparation, implemented MVP closure, production maturity, ITSM modules, automation, AI, enterprise SaaS, and optional AKS work.

The sequence is deliberate. Later phases depend on reliable data, authorization, workflows, and operations established earlier.

## 2. Current programme position

- The supplied repository documents a **mostly implemented Phase 1 Serviqora Request foundation**.
- The immediate activity is **Phase 0 validation plus Phase 1 closure** on a normal development workstation and CI runner.
- The next product-development phase is **Phase 2 Request production maturity**.
- Kubernetes/AKS is **not** the next implementation phase.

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

## 3. Delivery model

### Branch and pull-request rules

- Protect `main`; do not let an AI agent work directly on it.
- Use one focused branch per capability.
- Ask Copilot/Claude for a plan before multi-file changes.
- Review every diff, migration, dependency, and infrastructure change.
- Require tests and documentation in the same pull request.

Recommended naming:

```text
chore/local-baseline
fix/<short-defect>
test/postgres-integration
test/frontend-e2e
feat/request-attachments
feat/sla-business-calendars
feat/incident-major-incident
infra/azure-production-hardening
spike/aks-decision
```

### Definition of done for every task

- Acceptance criteria pass.
- Tenant scope and authorization are tested positively and negatively.
- Database changes have reversible Alembic migrations.
- API contracts and UI behavior are documented.
- Relevant tests, lint, type checks, and builds pass.
- Telemetry and operational failure behavior are considered.
- No secret or generated artifact is committed.

## 4. Phase 0 — Developer setup and baseline validation

### Layman explanation

Before extending a building, confirm that the tools, power supply, drawings, and safety checks work. This phase does not add customer features; it prevents later development from being built on an unreliable workstation or broken baseline.

### Main work

1. Install VS Code, Git, Docker Desktop/Engine, Python 3.12, Node.js 22 LTS, Azure CLI, and recommended extensions.
2. Import the repository into a private Git repository and create a clean baseline commit.
3. Add/confirm `.github/copilot-instructions.md`.
4. Run `docker compose config`, build containers, and start PostgreSQL, backend, and frontend.
5. Verify health endpoint, OpenAPI, login, registration, request submission, agent queue, workflow, comments, logout, and privacy behavior.
6. Run backend tests, Ruff, mypy, migrations, and PostgreSQL integration smoke checks.
7. Run `npm ci`, frontend lint, TypeScript/build, and browser smoke tests.
8. Validate CI, Bicep compilation, shell scripts, and Mermaid rendering.
9. Fix only genuine baseline defects; do not add major features.

### Exit gate

- A new developer can clone, configure, run, test, and stop the project using documented steps.
- CI is green.
- The working tree is clean.
- No unresolved critical security or tenant-isolation defect exists.

### Suggested Copilot/Claude task order

1. Read-only repository onboarding report.
2. Local Compose validation.
3. Backend validation and minimal fixes.
4. Frontend validation and minimal fixes.
5. CI/infrastructure validation.
6. Manual browser checklist and closure report.

### Learning and portfolio value

- Demonstrates professional source control, containers, CI, test discipline, and environment troubleshooting.
- Useful for cloud support, DevOps, platform engineering, and architect interviews.

## 5. Phase 1 — Serviqora Request foundation closure

### Layman explanation

This is the minimum safe service-desk journey: a customer requests help, an agent works it, and both see only what they are authorized to see.

### Already documented as implemented

- Organizations and role-based memberships.
- Secure access and rotating/revocable refresh sessions.
- Service projects and request types.
- Portal submission, role-aware queues, workflow transitions, public replies, private notes, audit history, and simple response targets.
- Alembic migration, Docker Compose, CI, Azure Bicep baseline, and backend API tests.

### Closure work

- Complete full frontend install/lint/build validation.
- Add PostgreSQL-based integration and concurrency tests for tenant scope, request numbering, and session rotation.
- Add frontend component tests and Playwright end-to-end coverage for critical journeys.
- Standardize API errors and user-visible error handling.
- Confirm pagination or explicit limits on list endpoints.
- Add demo/seed data command for repeatable demonstrations.
- Verify accessibility basics and role-aware navigation.
- Compile Bicep and complete an Azure development-environment dry run or what-if.

### Exit gate

A complete browser-tested flow must pass for owner, agent, and customer roles, including negative access checks and internal-note privacy.

### Suggested branches

```text
test/postgres-integration
test/request-concurrency
test/frontend-components
test/playwright-critical-journeys
feat/demo-seed-data
fix/standard-api-errors
```

## 6. Phase 2 — Serviqora Request production maturity

### Layman explanation

The MVP can demonstrate the idea. This phase makes it usable by a real service-desk team every day.

### Workstreams and recommended sequence

#### 2.1 Identity and people operations

- Invitations, activation, password reset, deactivation, and audit.
- Agent teams, assignment groups, project membership, skill tags, and workload visibility.
- Project-scoped permission matrix.

#### 2.2 Request model and experience

- Dynamic forms and custom fields.
- Participants, watchers, links, child tasks, templates, and fulfilment tasks.
- Attachments with storage abstraction, Azure Blob Storage adapter, validation, malware-scanning hook, and access control.

#### 2.3 Queue, search, and assignment

- Pagination, filtering, full-text search, sorting, saved filters, configurable queues, bulk actions, assignment rules, and round-robin/skills-based options.

#### 2.4 SLA engine

- SLA definitions, goals, business calendars, holidays, pause conditions, warning thresholds, breach events, recalculation, reports, and audit history.

#### 2.5 Communication

- Outbound notifications, inbound email-to-request, thread correlation, templates, unsubscribe/preferences, delivery tracking, and retry handling.

#### 2.6 Approvals, satisfaction, and reporting

- Approval chains and delegation.
- Customer satisfaction surveys.
- Dashboards for queue age, first response, resolution, SLA, reassignment, reopen, throughput, and trends.

#### 2.7 Quality and operations

- PostgreSQL integration suite, browser end-to-end suite, performance smoke tests, tracing, dashboards, alerts, backup, and restore drill.

### Exit gate

- A service-desk pilot team can operate for a defined pilot period without manual database intervention.
- Attachments, email, SLAs, and approvals have secure failure handling and audit trails.
- Operational dashboards and restore procedures are tested.

### Example branch sequence

```text
feat/member-invitations
feat/agent-teams
feat/request-attachments
feat/request-custom-fields
feat/request-search-pagination
feat/configurable-queues
feat/sla-business-calendars
feat/email-notifications
feat/email-ingestion
feat/request-approvals
feat/csat-reporting
```

## 7. Phase 3 — Core ITSM expansion

### Layman explanation

Move from handling individual requests to managing outages, recurring causes, controlled production changes, and catalog services.

### Recommended sequence

1. Shared service and ownership model.
2. Serviqora Incident.
3. Major-incident coordination.
4. Problem and known-error management.
5. Serviqora Change.
6. Service Catalog and fulfilment orchestration.

### Key engineering work

- New domain models, workflows, authorization matrices, links, histories, approvals, and reports.
- Event/outbox foundation for cross-module updates.
- Service/CI relationships used without forcing a full CMDB before Phase 4.

### Exit gate

Incident, Problem, Change, and Catalog journeys are browser-tested, auditable, and linked to services and requests.

## 8. Phase 4 — Knowledge and Assets

### Layman explanation

Agents need reliable answers and context about the equipment and services involved.

### Recommended sequence

1. Knowledge taxonomy, article lifecycle, permissions, versioning, feedback, and search.
2. Request-time knowledge suggestions and deflection metrics.
3. Asset/CI schema, lifecycle, ownership, imports, and relationship types.
4. Reconciliation, data-quality rules, service maps, and links to operational records.
5. Optional advanced search service only after scale measurements justify it.

### Exit gate

Knowledge and asset data have owners, quality rules, secure visibility, audit history, and measurable operational use.

## 9. Phase 5 — Automation, integrations, on-call, and Status

### Layman explanation

Connect Serviqora to the systems that detect problems and automate repetitive service work.

### Recommended sequence

1. Durable outbox and worker processing.
2. Integration credentials and secret-management model.
3. Webhook framework and idempotency.
4. Trigger-condition-action automation engine.
5. Monitoring/alert ingestion and correlation.
6. On-call schedules and escalation.
7. Serviqora Status and subscriber communications.

### Exit gate

Automations can be safely retried, audited, disabled, and rolled back; alert-to-incident and on-call flows are tested end to end.

## 10. Phase 6 — Serviqora AI and AIOps

### Layman explanation

Use AI as an evidence-backed co-pilot after the platform has trustworthy data—not as an uncontrolled replacement for operators.

### Recommended sequence

1. Define AI governance, approved use cases, prohibited actions, evaluation data, and privacy controls.
2. Read-only assistance: summarization, classification, knowledge suggestions, duplicate detection.
3. Recommendations: assignment, priority, response, change risk, correlation, and probable causes.
4. Controlled actions with explicit human approval and policy checks.
5. Continuous evaluation, drift monitoring, cost controls, and kill switches.

### Exit gate

Each AI feature meets accuracy, safety, privacy, audit, evidence, and human-control thresholds defined before implementation.

## 11. Phase 7 — Enterprise SaaS and commercial readiness

### Layman explanation

Turn a product into a dependable business service that enterprise customers can buy, govern, and audit.

### Workstreams

- Enterprise identity: Entra ID, OIDC/SAML, SCIM, MFA/conditional-access compatibility.
- Tenant lifecycle: provisioning, suspension, export, deletion, and support tooling.
- Commercial: plans, entitlements, metering, trials, billing integration, invoices, and usage reporting.
- Security/compliance: threat modeling, vulnerability management, penetration testing, privacy, retention, residency, audit exports, SOC 2/ISO readiness.
- Reliability: service objectives, load/capacity tests, DR, backup/restore, release/rollback, incident response, and multi-region ADR.
- Customer operations: support model, service status, runbooks, release notes, and enterprise onboarding.

### Exit gate

A production-readiness review confirms commercial, legal, security, support, reliability, and operational requirements.

## 12. Phase 8 — Optional Kubernetes/AKS evolution

### Layman explanation

AKS gives more control, but also creates a platform that must be secured, upgraded, observed, and staffed. Adopt it only when that trade-off is justified.

### Decision triggers

- Required custom Kubernetes operators/CRDs.
- Specialized GPU or node-pool scheduling.
- Service-mesh or pod-level network requirements not met by Container Apps.
- Kubernetes-native products that cannot run appropriately elsewhere.
- Multi-cluster platform requirements.
- Measured cost/performance/reliability advantage with an owning team.

### Migration approach

1. Create an ADR and proof of concept.
2. Build an AKS landing zone, identity, policy, ingress, secrets, observability, and GitOps path.
3. Migrate one low-risk stateless workload.
4. Compare operations and cost against Container Apps.
5. Expand only if the evidence remains positive.
6. Keep managed PostgreSQL and other managed services unless a separate decision justifies change.

## 13. Cross-phase engineering rules

- Preserve tenant boundaries in schema, queries, logs, caches, object storage, search indexes, and events.
- Add migrations for every schema change.
- Add authorization tests for every action and data view.
- Use an outbox or equivalent durable pattern before asynchronous integrations.
- Prefer managed Azure services where they reduce undifferentiated operations.
- Do not mark roadmap modules implemented because navigation cards or placeholder pages exist.
- Record significant decisions as ADRs.

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
