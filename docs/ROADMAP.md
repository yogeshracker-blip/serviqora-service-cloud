# Serviqora product roadmap

## 1. Roadmap purpose

This roadmap maps every product module to the complete development sequence. It distinguishes the supplied implementation from recommended future delivery.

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

## 2. Module-to-phase map

| Capability | Phase | Delivery status |
|---|---:|---|
| Organization, roles, sessions, service projects, portal, queue, request workflow | 1 | Implemented foundation; closure validation required |
| Teams, invitations, SLAs, attachments, email, search, approvals, analytics | 2 | Planned next |
| Serviqora Incident | 3 | Planned |
| Problem and known-error management | 3 | Planned |
| Serviqora Change | 3 | Planned |
| Service Catalog | 3 | Planned |
| Serviqora Knowledge | 4 | Planned |
| Serviqora Assets / CMDB | 4 | Planned |
| Serviqora Automate | 5 | Planned; event/audit foundations exist |
| Monitoring integrations and alert operations | 5 | Planned |
| On-call and escalation | 5 | Planned |
| Serviqora Status | 5 | Planned |
| Serviqora AI / AIOps | 6 | Planned after governance and data readiness |
| Enterprise identity, billing, compliance, resilience | 7 | Planned |
| AKS migration | 8 | Optional |

## 3. Serviqora Request

### Current foundation — Phase 1

Organizations, roles and member administration, service projects, request types, portal, role-aware queues, controlled workflow, public replies, internal-note privacy, audit history, secure refresh sessions, transaction-safe request numbering, and simple priority-based response targets.

### Production maturity — Phase 2

- Invitations, teams, assignment groups, project permissions, skills, and workload routing.
- Dynamic forms, custom fields, attachments, participants, linked requests, child tasks, and templates.
- Search, pagination, saved filters, configurable queues, and bulk operations.
- Business-calendar SLAs, pause rules, warnings, breaches, escalations, and reports.
- Email ingestion, outbound notifications, threading, preferences, and delivery tracking.
- Approvals, fulfilment tasks, customer satisfaction, dashboards, and exports.

## 4. Serviqora Incident — Phase 3

- Incident records, impact, urgency, and priority calculation.
- Service and asset relationships.
- Major-incident declaration, command roles, timeline, war-room links, and stakeholder communication.
- Resolution, recovery, post-incident review, corrective actions, and problem linkage.
- Metrics such as acknowledge time, restore time, recurrence, and customer impact.

## 5. Problem and known-error management — Phase 3

- Problem records and ownership.
- Root-cause analysis methods and evidence.
- Known errors, workarounds, and publishing controls.
- Recurring incident detection and linkage.
- Corrective actions, risk acceptance, and closure verification.

## 6. Serviqora Change — Phase 3

- Standard, normal, and emergency change types.
- Risk scoring, approvals, segregation of duties, and evidence.
- Implementation, validation, communication, and rollback plans.
- Maintenance windows, conflict detection, change calendar, and freeze periods.
- Post-implementation review and change-success analytics.

## 7. Service Catalog — Phase 3

- Catalog categories and items.
- Friendly request forms separated from internal fulfilment work.
- Approvals, fulfilment tasks, ownership, target times, cost, and eligibility.
- Employee, cloud, access, infrastructure, and business-service request patterns.

## 8. Serviqora Knowledge — Phase 4

- Draft-review-publish lifecycle.
- Permissions, versioning, categories, ownership, review dates, and retirement.
- Full-text search first; semantic search only when justified.
- Feedback, usefulness scoring, request deflection, and article analytics.
- Grounded AI answers introduced only in Phase 6.

## 9. Serviqora Assets / CMDB — Phase 4

- Asset and configuration-item types.
- Ownership, lifecycle, warranty, compliance, location, and financial metadata.
- Imports, discovery adapters, reconciliation, duplicate handling, and data quality.
- Relationships among services, applications, databases, servers, cloud resources, and users.
- Request, incident, problem, change, and knowledge linkage.

## 10. Serviqora Automate — Phase 5

- Triggers, conditions, actions, schedules, and reusable templates.
- Webhooks, secure credentials, retries, backoff, idempotency, and dead-letter/failure handling.
- Execution history, observability, approval gates, suspension, and rollback behavior.
- Sandboxing and limits for customer-authored automation.

## 11. Monitoring, alert operations, and on-call — Phase 5

- Alert ingestion from Azure Monitor and other supported monitoring systems.
- Normalization, deduplication, correlation, suppression, and service mapping.
- Automatic incident creation and update.
- Schedules, rotations, overrides, escalation policies, acknowledgement, and handoff.

## 12. Serviqora Status — Phase 5

- Service components and current health.
- Public incidents, maintenance, updates, and resolution messages.
- Subscriber preferences and notification delivery.
- Branded pages, history, analytics, and major-incident integration.

## 13. Serviqora AI and AIOps — Phase 6

### Initial low-risk assistance

- Request classification and summarization.
- Suggested priority, assignment, response, and knowledge.
- Duplicate and similar-record detection.

### Advanced governed assistance

- Event correlation, probable-cause analysis, change-risk assistance, SLA breach prediction, and automation recommendations.
- Guarded remediation with explicit human approval and policy enforcement.

### Required controls

Evidence, audit, tenant isolation, approved models, evaluation datasets, safety filtering, cost limits, drift monitoring, human override, and kill switch.

## 14. Enterprise SaaS and commercial platform — Phase 7

- Entra ID SSO, SAML/OIDC, SCIM, session administration, and enterprise provisioning.
- Plans, entitlements, metering, trials, billing integration, and tenant lifecycle.
- Data retention, export, deletion, residency, legal/privacy controls, and audit exports.
- Security/compliance programme, penetration testing, supply-chain controls, and vulnerability operations.
- SLOs, load tests, DR, multi-region decisions, platform support, and release operations.

## 15. Optional AKS evolution — Phase 8

AKS is not a product module and not an automatic milestone. It is an infrastructure option evaluated only after a formal capability, cost, reliability, or platform-engineering need is demonstrated.

## 16. Sequencing dependencies

```text
Request foundation
-> Request production maturity
-> Core ITSM
-> Knowledge and Assets
-> Automation and operational integrations
-> Governed AI
-> Enterprise commercialization
-> Optional AKS only if justified
```

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
