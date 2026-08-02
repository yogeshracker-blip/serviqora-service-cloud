# Product Requirements Document: Serviqora Service Cloud

## 1. Product identity

Serviqora Service Cloud is an Azure-first enterprise service-operations platform. Its promise is **Service operations, intelligently unified.**

The platform is intended to grow beyond a basic ticket tracker into a unified environment for request management, ITSM, employee services, customer support, cloud and security operations, assets, knowledge, automation, status communication, and governed AI assistance.

## 2. Problem statement

Organizations often run service delivery through disconnected inboxes, spreadsheets, chat messages, monitoring tools, asset repositories, and project trackers. This produces four major problems:

- Customers do not know where to request help or check progress.
- Agents lack governed queues, ownership, SLAs, and reusable knowledge.
- Operations teams cannot connect alerts, incidents, changes, assets, and services.
- Leaders cannot trust reporting because data and workflows are inconsistent.

In layman terms, Serviqora aims to replace a scattered collection of service tools with one controlled service-operations system.

## 3. Product goals

1. Provide one portal for employees and external customers.
2. Give agents prioritized queues, workflows, context, and collaboration tools.
3. Implement accepted ITSM practices without making the system unnecessarily complex.
4. Maintain strict organization-level tenant isolation.
5. Support Azure-first deployment while retaining portable application code.
6. Add automation and AI only with auditability, approval, and safety controls.
7. Become commercially operable as an enterprise SaaS platform.

## 4. Non-goals for the current MVP

The current MVP does not claim full parity with Jira Service Management, ServiceNow, PagerDuty, or dedicated CMDB and observability platforms. It does not yet include production-grade business-calendar SLAs, full email processing, attachments, configurable forms, Incident/Problem/Change, CMDB, knowledge authoring, on-call, status pages, AI execution, billing, SSO, or SCIM.

## 5. Target users

| User | What the user needs |
|---|---|
| Employee or external customer | Submit a clear request, attach information, receive updates, and track progress |
| Service-desk agent | Work prioritized queues, communicate safely, follow workflows, and meet SLAs |
| Team lead or service owner | Manage teams, workload, queues, service quality, and reports |
| Incident manager | Coordinate major incidents, timelines, communication, and follow-up |
| Problem manager | Find root causes, known errors, workarounds, and recurring patterns |
| Change manager / approver | Evaluate risk, approve changes, schedule work, and reduce change failure |
| Knowledge manager | Create, approve, publish, and improve reusable guidance |
| Asset / CMDB administrator | Track assets, configuration items, ownership, lifecycle, and relationships |
| Automation administrator | Build governed trigger-condition-action rules and integrations |
| Platform / cloud / security team | Integrate monitoring, cloud operations, SecOps, and infrastructure workflows |
| SaaS administrator | Manage tenants, entitlements, compliance, billing, and platform operations |

## 6. Product principles

- **Tenant isolation first:** no organization may read or modify another organization's data.
- **Customer privacy by design:** internal notes and agent-only fields must never leak to customers.
- **Workflow over free-form updates:** state changes must be authorized and auditable.
- **Modular monolith first:** do not create microservices without a measurable reason.
- **Azure-first, portable application:** Azure is the supported production target, while containers, PostgreSQL, and HTTP APIs avoid unnecessary lock-in.
- **Evidence-based AI:** AI output must show evidence, remain auditable, and support human control.
- **No false completeness:** planned modules must be labeled planned until implemented and tested.

## 7. Release and development phases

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

## 8. Functional requirements by phase

### Phase 0 — Developer setup and baseline validation

**Layman meaning:** make sure the workshop, tools, and safety checks work before building more rooms.

Requirements:

- A documented Windows/Linux/macOS setup path.
- Git repository and protected main branch.
- Docker Compose startup for frontend, backend, and PostgreSQL.
- Backend unit/API tests, lint, type checks, and migrations.
- Frontend dependency install, type validation, lint, build, and browser smoke test.
- CI validation for application, infrastructure, and documentation artifacts.
- No committed secrets, local databases, dependency folders, or generated tokens.

### Phase 1 — Serviqora Request foundation

**Layman meaning:** prove that a customer can ask for help and an authorized agent can resolve it safely.

Requirements:

- Workspace registration and organization ownership.
- Organization memberships and role-aware experiences.
- Owner, administrator, agent, approver, and customer roles.
- Revocable server-side authenticated sessions.
- Tenant-scoped service projects and request types.
- Customer portal and agent request queue.
- Transaction-safe request numbering.
- Authorized workflow transitions.
- Public replies and private internal notes.
- Priority-based response target foundation.
- Audit events and database migrations.
- Azure Container Apps deployment baseline.

### Phase 2 — Serviqora Request production maturity

**Layman meaning:** turn the working service-desk prototype into something a real support organization can rely on daily.

Requirements:

- Email invitations, activation, password reset, and member lifecycle.
- Agent teams, assignment groups, project permissions, skills, and workload routing.
- Configurable request forms, custom fields, request participants, linked requests, and child tasks.
- Attachments using a storage abstraction and Azure Blob Storage in Azure.
- File validation and malware-scanning integration.
- Search, pagination, sorting, saved filters, bulk operations, and configurable queues.
- SLA policies, business calendars, holidays, pause conditions, warnings, breaches, and reports.
- Outbound email, inbound email-to-request, threading, and notification templates.
- Approvals and service-request fulfilment tasks.
- Customer satisfaction, operational dashboards, exports, and reports.
- PostgreSQL integration tests, concurrency tests, frontend tests, and browser end-to-end tests.

### Phase 3 — Core ITSM expansion

**Layman meaning:** manage outages, recurring causes, controlled production changes, and repeatable catalog services.

Requirements:

- Serviqora Incident, including impact, urgency, priority, major incidents, command roles, timelines, communications, and post-incident review.
- Problem records, root-cause analysis, known errors, workarounds, and incident linkage.
- Serviqora Change, including change types, risk, approvals, implementation/validation/rollback plans, calendars, conflicts, and post-implementation review.
- Service Catalog items, approvals, fulfilment workflows, tasks, ownership, and cost metadata.

### Phase 4 — Knowledge and Assets

**Layman meaning:** give agents trusted answers and show which device, application, database, or cloud service is affected.

Requirements:

- Serviqora Knowledge draft-review-publish lifecycle, versioning, permissions, categories, search, feedback, and request deflection.
- Serviqora Assets asset types, configuration-item types, imports, ownership, lifecycle, compliance, relationships, and links to requests/incidents/changes.
- Service mapping and CMDB relationship visualization.
- Data-quality rules, ownership, reconciliation, and auditability.

### Phase 5 — Automation, integrations, on-call, and Status

**Layman meaning:** let systems create and route work automatically, wake the right person, and communicate service health publicly.

Requirements:

- Serviqora Automate trigger-condition-action engine.
- Scheduled rules, webhooks, secrets, retries, idempotency, execution logs, failure handling, templates, and human approval steps.
- Monitoring and alert ingestion, deduplication, correlation, service mapping, and automatic incident creation.
- On-call schedules, rotations, overrides, escalations, acknowledgement, and notification channels.
- Serviqora Status components, public incidents, maintenance, subscribers, branded pages, and health history.

### Phase 6 — Serviqora AI and AIOps

**Layman meaning:** add an assistant that helps people decide and act, but does not secretly control production.

Requirements:

- Request classification, priority and assignment recommendations.
- Summaries, suggested replies, knowledge recommendations, and duplicate detection.
- Incident correlation, similar-incident retrieval, root-cause assistance, change-risk assistance, SLA breach prediction, and automation recommendations.
- Guarded remediation with explicit authorization and human approval.
- Tenant isolation, evidence display, prompt/response audit, evaluation datasets, safety filters, monitoring, and kill switches.

### Phase 7 — Enterprise SaaS and commercial readiness

**Layman meaning:** make the product safe, supportable, billable, auditable, and reliable for enterprise customers.

Requirements:

- Microsoft Entra ID OIDC/SAML SSO, MFA compatibility, SCIM, session administration, and enterprise provisioning.
- Subscription plans, trials, entitlements, usage metering, licensing, invoicing integration, tenant suspension, and deletion.
- Data retention, export, deletion, residency, privacy, legal-hold options, and audit exports.
- SOC 2 and ISO 27001 readiness activities, vulnerability management, penetration testing, threat modeling, and supply-chain controls.
- Backup/restore testing, disaster recovery, service objectives, load testing, rate limiting, capacity planning, and multi-region decision records.
- Customer support, release management, incident response, status communication, and operational runbooks for Serviqora itself.

### Phase 8 — Optional Kubernetes/AKS evolution

**Layman meaning:** move to a more complex container platform only when the simpler platform is demonstrably insufficient.

Requirements before approval:

- A documented capability gap in Azure Container Apps.
- Total-cost and staffing analysis.
- Platform-engineering ownership.
- Security, networking, observability, backup, and upgrade plans.
- A staged migration plan with rollback.
- No assumption that all components must move together.

## 9. Non-functional requirements

### Security

- Tenant isolation in schemas, queries, caches, logs, events, and files.
- Least privilege, managed identity, secret rotation, and secure defaults.
- Field-level and transition-level authorization.
- Auditability for security-sensitive and business-sensitive actions.
- Dependency, container, and infrastructure scanning.

### Reliability

- Transactional integrity for numbering and state transitions.
- Idempotency for retried writes and asynchronous processing.
- Defined availability targets, recovery time, and recovery point objectives before production.
- Tested backup, restore, rollback, and incident runbooks.

### Performance and scale

- Pagination for unbounded lists.
- Search and indexes aligned with measured query behavior.
- Background processing for long-running operations.
- Load tests and capacity targets before enterprise release.

### Accessibility and experience

- Keyboard navigation, semantic labels, readable errors, responsive layouts, and accessible contrast.
- Clear role-aware navigation and no customer exposure to internal controls.

### Maintainability

- Typed contracts, migrations, tests, ADRs, and documentation updates.
- Modular boundaries inside the monolith.
- No broad dependency upgrade without a dedicated review.

## 10. Success measures

- Self-service adoption and request deflection.
- Median first response and resolution time.
- SLA attainment and breach rate.
- Reassignment, reopen, and escalation rate.
- Customer satisfaction.
- Agent throughput and queue age.
- Incident recurrence, mean time to acknowledge, and mean time to restore.
- Change success/failure rate.
- Knowledge usefulness and search success.
- Asset/CMDB data quality.
- Automation hours saved and automation failure rate.
- AI recommendation acceptance, accuracy, safety, and override rate.
- Platform availability, recovery performance, and tenant-support metrics.

## 11. Phase governance

Each phase requires:

1. Product scope and acceptance criteria.
2. Architecture and threat-model review.
3. Data model and Alembic migrations.
4. API and UI contracts.
5. Positive and negative authorization tests.
6. Operational telemetry and runbooks.
7. Documentation and release notes.
8. A reviewed pull request and release gate.

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
