# Azure deployment guide

## 1. Deployment position

Serviqora Service Cloud is an **Azure-first application**. The application remains portable because it uses containers, PostgreSQL, HTTP APIs, and open-source frameworks, but the supported production infrastructure in this repository targets Azure.

The initial compute platform is **Azure Container Apps**, not AKS.

## 2. Deployment sequence and project phases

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

Infrastructure work follows the product sequence:

- Phases 0–1 validate local, CI, and development Azure foundations.
- Phase 2 hardens storage, asynchronous work, notifications, monitoring, backup, and pilot operations.
- Phases 3–5 add event/integration capacity as modules require it.
- Phase 6 adds governed AI services only after approval.
- Phase 7 adds enterprise edge, identity, compliance, DR, and commercial operations.
- Phase 8 evaluates AKS only if Container Apps has a measured capability gap.

## 3. Current Azure architecture

```text
Internet user
  -> Azure Container Apps external ingress
  -> Serviqora Web: React build served by Nginx
  -> Nginx /api reverse proxy
  -> Serviqora API: internal Container Apps ingress
  -> Azure Database for PostgreSQL Flexible Server over private networking

Supporting services:
  Azure Container Registry
  Azure Key Vault
  User-assigned managed identity
  Azure Blob Storage foundation
  Log Analytics
  Application Insights
  Azure Container Apps migration job
```

## 4. Why both frontend and backend use Container Apps initially

The frontend could later move to a static hosting option, but the current Nginx container provides same-origin `/api` proxying, an internal-only backend, environment-independent frontend images, and one deployment model.

## 5. Network and identity model

- Container Apps environment integrated with a VNet infrastructure subnet.
- PostgreSQL deployed in a delegated subnet with public network access disabled.
- Private DNS for database resolution.
- FastAPI internal ingress; web application external ingress.
- User-assigned managed identity attached to workloads.
- Key Vault for application/database secrets in the current baseline.
- A later hardening step should evaluate Microsoft Entra authentication to PostgreSQL.

## 6. Environment progression

### Local

Docker Compose runs frontend, API, and PostgreSQL. It is for development and troubleshooting, not production.

### Development Azure environment

Purpose: validate Bicep, images, migration job, private database networking, identity, logs, and application behavior at low cost.

Recommended resource group: `rg-serviqora-dev`.

### Test/integration environment

Purpose: automated PostgreSQL integration, browser E2E, integration adapters, upgrade/migration rehearsal, and non-production load tests.

Recommended resource group: `rg-serviqora-test`.

### Staging environment

Purpose: production-like release candidate, security validation, data migration rehearsal, rollback test, and business acceptance.

Recommended resource group: `rg-serviqora-stage`.

### Production environment

Purpose: customer workloads with approvals, monitoring, backup, high availability, incident response, and formal change controls.

Recommended resource group: `rg-serviqora-prod`.

For stronger isolation, use separate Azure subscriptions for production and non-production.

## 7. Phase 0–1 deployment actions

1. Install Azure CLI and required extensions.
2. Authenticate and select the subscription.
3. Compile Bicep and run `what-if`.
4. Deploy a development resource group.
5. Build frontend/backend images in ACR.
6. Deploy internal API, external web app, and migration job.
7. Run Alembic migration job.
8. Validate health, logs, traces, request journey, and database connectivity.
9. Confirm no secrets are printed or stored in Git.
10. Record costs and deployment observations.

## 8. Phase 2 infrastructure additions

- Complete application integration with Blob Storage for attachments.
- Select and implement malware-scanning pattern.
- Add reliable asynchronous processing for email, scanning, notifications, and reports when required.
- Add alert rules, action groups, availability tests, dashboards, budgets, backup monitoring, and restore drill.
- Add custom domain and managed TLS for pilot use.
- Add Azure Front Door Premium/WAF before broad public launch where approved.
- Add staging approvals and tested rollback.

## 9. Phases 3–5 infrastructure additions

Introduce services only when module requirements justify them:

- Service Bus/Event Grid for durable events and integration flows.
- Container Apps Jobs for finite/background processing.
- Additional worker Container Apps for continuous consumers.
- Notification services for stakeholder, on-call, and status communication.
- Search service only after measured search requirements.
- Expanded dashboards, service maps, and operational alerts.

## 10. Phase 6 AI infrastructure

Potential services include Azure OpenAI or Microsoft Foundry, AI Search, and content-safety controls. Before deployment, complete:

- Data classification and residency review.
- Model approval and threat model.
- Private-networking and identity design.
- Evaluation, monitoring, audit, budget, and kill-switch design.

These services are not current runtime dependencies.

## 11. Phase 7 production and enterprise hardening

- Azure Front Door Premium and WAF.
- Custom domains, certificates, DNS, and DDoS/edge decisions.
- Defender for Cloud, Azure Policy, image and dependency scanning.
- PostgreSQL high availability, backup retention, point-in-time restore, and recovery drills.
- Key Vault/Storage private endpoints when deployment/operations are automated.
- Entra workload federation for CI/CD; no long-lived client secrets.
- Separate production/non-production subscriptions, management groups, policy, budgets, tags, and access reviews.
- SLO dashboards, alert routing, on-call, incident runbooks, release approvals, and DR plan.
- Multi-region architecture only after business recovery requirements are defined.

## 12. Domain plan

```text
serviqora.com            Corporate site
app.serviqora.com        Main application
api.serviqora.com        Optional public API later
status.serviqora.com     Serviqora Status
support.serviqora.com    Customer support entry point
```

The current API remains internal behind the frontend proxy, so a public API hostname is not required initially.

## 13. Deployment commands

See `infrastructure/azure/README.md` for prerequisites and scripts.

Bash example:

```bash
export POSTGRES_ADMIN_PASSWORD='replace-with-a-strong-password'
export APPLICATION_SECRET_KEY='replace-with-at-least-32-random-characters'
export ENVIRONMENT_NAME='dev'
export LOCATION='centralindia'
export DEPLOYER_PRINCIPAL_ID='your-entra-object-id'
./infrastructure/azure/scripts/deploy.sh
```

PowerShell example:

```powershell
$env:POSTGRES_ADMIN_PASSWORD = 'replace-with-a-strong-password'
$env:APPLICATION_SECRET_KEY = 'replace-with-at-least-32-random-characters'
$env:ENVIRONMENT_NAME = 'dev'
$env:LOCATION = 'centralindia'
$env:DEPLOYER_PRINCIPAL_ID = 'your-entra-object-id'
./infrastructure/azure/scripts/deploy.ps1
```

## 14. Release and rollback rules

- Build immutable image tags; do not rely only on `latest`.
- Run migrations through an explicit job.
- Prefer backward-compatible expand/migrate/contract schema changes.
- Validate revisions before shifting traffic.
- Record deployment, migration, rollback, and incident runbooks.
- Never run an automatic destructive migration without approval and backup validation.

## 15. AKS position

AKS is optional Phase 8 work. Do not move to AKS simply because Kubernetes manifests exist. The decision must be supported by capability, staffing, cost, reliability, and ownership evidence.

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
