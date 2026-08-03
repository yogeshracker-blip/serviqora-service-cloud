# Serviqora Phase 0-8 implementation playbooks

This directory is the authoritative execution guide for developing Serviqora Service Cloud. The documents are intentionally procedural. They include Windows PowerShell, VS Code, Podman Desktop, GitHub, Azure portal, Azure CLI, database, backend, frontend, test, security, troubleshooting, rollback, and completion steps.

## Required reading order

| Order | Guide | Outcome |
|---:|---|---|
| 1 | `00-MASTER-DEVELOPMENT-SEQUENCE.md` | Understand scope, dependencies, status, and gates |
| 2 | `01-PHASE-0-LOCAL-BASELINE.md` | Establish a clean local development and CI baseline |
| 3 | `02-PHASE-1-FOUNDATION-STABILIZATION.md` | Harden the current Serviqora Request foundation |
| 4 | `03-PHASE-1.5-LOCAL-KUBERNETES.md` | Run and troubleshoot the product on Kind with Podman Desktop |
| 5 | `04-PHASE-2-REQUEST-PRODUCTION.md` | Build production-grade Request features and deploy to Azure Container Apps |
| 6 | `05-PHASE-3-CORE-ITSM.md` | Implement Incident, Problem, Change, and Service Catalog |
| 7 | `06-PHASE-4-KNOWLEDGE-ASSETS.md` | Implement Knowledge and Assets/CMDB foundations |
| 8 | `07-PHASE-5-AUTOMATION-OPERATIONS.md` | Implement automation, integrations, observability, on-call, and Status |
| 9 | `08-PHASE-6-AI-AIOPS.md` | Add governed AI and AIOps capabilities |
| 10 | `09-PHASE-7-ENTERPRISE-SAAS.md` | Add enterprise identity, SaaS control plane, security, reliability, and compliance |
| 11 | `10-PHASE-8-PLATFORM-AKS.md` | Harden Container Apps and decide whether production AKS is justified |

## Current repository status

- Phase 0: documentation and baseline tooling supplied; local execution must be performed on the developer workstation.
- Phase 1: a working MVP foundation exists; stabilization tasks remain.
- Phase 1.5: Kustomize assets and PowerShell scripts supplied; local Kind execution must be performed on the developer workstation.
- Phases 2-8: implementation playbooks only. They are not represented as completed product functionality.

## Non-negotiable rule

Do not skip a phase gate because a later feature looks more interesting. Each phase depends on security, data, testing, and operational foundations established earlier.
