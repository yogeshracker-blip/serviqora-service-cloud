# Serviqora product roadmap

This document is a product summary. The executable implementation source is `docs/development-plan/00-MASTER-DEVELOPMENT-SEQUENCE.md` and the phase-specific guides in the same directory.

## Current foundation

Serviqora Request currently includes organizations, roles, member administration, service projects, request types, a customer portal, role-aware queues, controlled workflow, public replies, internal-note privacy, audit history, and simple priority-based response targets.

## Phase 2: Serviqora Request production maturity

Invitations, teams, assignment groups, attachments, Azure Blob Storage, dynamic/versioned forms, configurable queues, business-calendar SLA policies, background processing, notifications/email channels, reporting, PostgreSQL integration coverage, Playwright coverage, and validated Azure development deployment.

## Phase 3: Core ITSM

- Serviqora Incident and major-incident command
- Problem management and known errors
- Serviqora Change with risk, approvals, calendar, implementation and rollback controls
- Service Catalog and fulfilment orchestration

## Phase 4: Knowledge and Assets

- Serviqora Knowledge with draft-review-publish, versioning, permissions, search, feedback, deflection, and analytics
- Serviqora Assets/CMDB with governed schemas, imports, relationships, lifecycle, ownership, and work-item linkage

## Phase 5: Automation and operations

Serviqora Automate, durable event/outbox processing, integrations, observability, on-call/escalation, alert ingestion/correlation, and Serviqora Status.

## Phase 6: AI and AIOps

Tenant-safe retrieval, request/incident assistance, evaluated recommendations, source evidence, human approval, privacy controls, cost controls, and optional guarded AIOps.

## Phase 7: Enterprise SaaS

Enterprise SSO/SCIM, tenant control plane, subscriptions/entitlements/metering, supply-chain security, SLOs, backup/restore/DR, privacy, and compliance-readiness controls.

## Phase 8: Platform engineering

Harden Azure Container Apps first. Adopt production AKS only when an approved ADR proves that custom operators, service mesh, GPU, complex networking, multi-cluster, or other requirements justify its operational cost.
