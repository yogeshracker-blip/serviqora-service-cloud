# Azure infrastructure

## 1. Purpose

This directory contains the production-oriented Azure baseline for Serviqora Service Cloud. The application is Azure-first, while containers and PostgreSQL retain portability.

The current target is **Azure Container Apps**. AKS remains an optional later decision.

## 2. Current files

- `bootstrap.bicep`: shared platform resources.
- `workload.bicep`: frontend/API Container Apps and Alembic migration job.
- `parameters/dev.bicepparam`: non-secret development defaults.
- `parameters/prod.bicepparam`: non-secret production defaults.
- `scripts/deploy.sh`: Bash deployment.
- `scripts/deploy.ps1`: PowerShell deployment.

## 3. Current resources

| Requirement | Azure service | Current state |
|---|---|---|
| React/Nginx web container | Azure Container Apps | Baseline implemented |
| FastAPI container | Internal Azure Container Apps ingress | Baseline implemented |
| One-time migrations | Azure Container Apps Job | Baseline implemented |
| Container images | Azure Container Registry | Baseline implemented |
| Database | Azure Database for PostgreSQL Flexible Server | Baseline implemented |
| Secrets | Azure Key Vault | Baseline implemented |
| Workload identity | User-assigned managed identity | Baseline implemented |
| Attachment storage foundation | Azure Blob Storage | Resource/RBAC implemented; app feature planned Phase 2 |
| Logs/metrics | Log Analytics | Baseline implemented |
| Tracing/APM | Application Insights | Baseline implemented |
| Private database path | VNet and private DNS | Baseline implemented |

## 4. Infrastructure sequence by project phase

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

### Phase 0–1

- Compile templates and run Azure `what-if`.
- Deploy development resources.
- Build images in ACR and run migrations.
- Validate private networking, identities, Key Vault, logs, traces, health, and cost.

### Phase 2

- Finish attachment integration with Blob Storage.
- Add malware-scanning design and asynchronous worker capacity.
- Add notification/email integration after provider ADR.
- Add alert rules, action groups, availability tests, dashboards, budgets, backup/restore drills, custom domain, TLS, and staged release controls.

### Phase 3–5

- Add durable messaging/event services only when Incident, automation, integration, alert, and on-call requirements need them.
- Add worker apps/jobs and dead-letter/failure monitoring.
- Add status notification and subscriber delivery infrastructure.

### Phase 6

- Add approved AI services, private access, identity, audit, evaluation, and cost controls only after AI governance approval.

### Phase 7

- Add enterprise edge/WAF, policy, compliance evidence, HA, DR, advanced security monitoring, subscription separation, and release governance.

### Phase 8

- Create a separate AKS landing-zone design and proof of concept only after an approved ADR. Do not convert these Bicep templates into AKS prematurely.

## 5. Prerequisites

- Azure subscription.
- Azure CLI and Container Apps extension.
- Permission to create resource groups, role assignments, identity, networking, PostgreSQL, Key Vault, Storage, ACR, Container Apps, and observability resources.

```bash
az login
az account set --subscription "YOUR-SUBSCRIPTION-ID"
az extension add --name containerapp --upgrade
```

## 6. Recommended safe deployment process

1. Create a feature/infrastructure branch.
2. Compile Bicep locally or in CI.
3. Run `az deployment group what-if`.
4. Review resource names, SKUs, networking, roles, secrets, and expected cost.
5. Deploy development first.
6. Run migrations through the job.
7. Validate application and telemetry.
8. Promote the same image digest through test, stage, and production.
9. Require approval for production.
10. Record rollback and cleanup commands.

## 7. Bash deployment

```bash
export POSTGRES_ADMIN_PASSWORD='replace-with-a-strong-database-password'
export APPLICATION_SECRET_KEY='replace-with-at-least-32-random-characters'
export ENVIRONMENT_NAME='dev'
export LOCATION='centralindia'
export DEPLOYER_PRINCIPAL_ID='your-entra-user-or-service-principal-object-id'
./infrastructure/azure/scripts/deploy.sh
```

## 8. PowerShell deployment

```powershell
$env:POSTGRES_ADMIN_PASSWORD = 'replace-with-a-strong-database-password'
$env:APPLICATION_SECRET_KEY = 'replace-with-at-least-32-random-characters'
$env:ENVIRONMENT_NAME = 'dev'
$env:LOCATION = 'centralindia'
$env:DEPLOYER_PRINCIPAL_ID = 'your-entra-user-or-service-principal-object-id'
./infrastructure/azure/scripts/deploy.ps1
```

## 9. Production hardening checklist

- Custom domain and managed TLS.
- Front Door Premium/WAF where approved.
- PostgreSQL HA and restore drill.
- Alert rules, action groups, dashboards, availability tests, and budgets.
- Defender for Cloud, image scanning, Azure Policy, and access reviews.
- Workload federation for CI/CD.
- Private endpoints for Key Vault/Storage after operational access is automated.
- Separate production/non-production subscriptions or equivalent boundaries.
- Immutable image tags, staged approvals, rollback, and DR runbooks.
- Cost review before enabling expensive SKUs or zone redundancy.

## 10. What is intentionally not provisioned yet

- AKS clusters.
- Azure AI services.
- Service Bus/Event Grid/Functions solely for appearance.
- Public API Management.
- Multi-region active-active architecture.
- Full production edge and compliance controls.

These should be introduced through the documented phases and ADRs, not added to the baseline without use cases.

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
