# Azure infrastructure

This directory is the production-oriented Azure deployment baseline for Serviqora Service Cloud.

## Platform decision

Serviqora is **Azure-first**. The application code remains containerized and portable, but the included production infrastructure is designed for Microsoft Azure, not AWS.

The initial deployment target is Azure Container Apps rather than AKS. Container Apps provides managed ingress, revisions, autoscaling, jobs, workload identity, and VNet integration without requiring the team to operate Kubernetes. AKS can be considered later if Serviqora needs custom Kubernetes operators, specialized networking, service-mesh control, or platform-level multi-cluster requirements.

## Azure services provisioned

| Requirement | Azure service |
|---|---|
| React web container | Azure Container Apps |
| FastAPI container | Azure Container Apps with internal ingress |
| One-time schema migrations | Azure Container Apps Job |
| Container images | Azure Container Registry |
| Relational database | Azure Database for PostgreSQL Flexible Server |
| Secrets | Azure Key Vault |
| Workload authentication | User-assigned managed identity |
| Attachments foundation | Azure Blob Storage |
| Logs and metrics | Log Analytics Workspace |
| Application telemetry | Application Insights |
| Private application-to-database traffic | Azure Virtual Network and private DNS |
| Infrastructure as code | Azure Bicep |

## Files

- `bootstrap.bicep`: creates shared Azure platform resources.
- `workload.bicep`: creates the frontend and backend Container Apps plus the Alembic migration job.
- `parameters/dev.bicepparam`: non-secret development defaults.
- `parameters/prod.bicepparam`: non-secret production defaults.
- `scripts/deploy.sh`: end-to-end Bash deployment.
- `scripts/deploy.ps1`: end-to-end PowerShell deployment.

## Prerequisites

- Azure subscription
- Azure CLI
- Azure CLI Container Apps extension
- Permission to create resource groups, role assignments, managed identities, networking, PostgreSQL, Key Vault, Storage, ACR, and Container Apps resources

```bash
az login
az account set --subscription "YOUR-SUBSCRIPTION-ID"
az extension add --name containerapp --upgrade
```

## Deploy from Bash

Run from the repository root:

```bash
export POSTGRES_ADMIN_PASSWORD='replace-with-a-strong-database-password'
export APPLICATION_SECRET_KEY='replace-with-at-least-32-random-characters'
export ENVIRONMENT_NAME='dev'
export LOCATION='centralindia'
export DEPLOYER_PRINCIPAL_ID='your-entra-user-or-service-principal-object-id'

./infrastructure/azure/scripts/deploy.sh
```

## Deploy from PowerShell

```powershell
$env:POSTGRES_ADMIN_PASSWORD = 'replace-with-a-strong-database-password'
$env:APPLICATION_SECRET_KEY = 'replace-with-at-least-32-random-characters'
$env:ENVIRONMENT_NAME = 'dev'
$env:LOCATION = 'centralindia'
$env:DEPLOYER_PRINCIPAL_ID = 'your-entra-user-or-service-principal-object-id'

./infrastructure/azure/scripts/deploy.ps1
```

## Deployment sequence

1. Create the Azure resource group.
2. Deploy private networking, PostgreSQL, ACR, Key Vault, Storage, observability, identity, and the Container Apps environment.
3. Build the backend and frontend images using ACR Tasks.
4. Deploy the internal API and external web application.
5. Create and start the Alembic migration job.
6. Verify the web URL and migration execution.

## Production hardening still required

Before public production launch:

- Add a verified custom domain such as `app.serviqora.com`.
- Add Azure Front Door Premium and Web Application Firewall for global edge protection.
- Restrict Key Vault and Storage through private endpoints after operational access patterns are confirmed.
- Enable Microsoft Entra authentication for PostgreSQL and remove password-based application database authentication.
- Configure backup restore drills, alert rules, action groups, dashboards, budgets, and Defender for Cloud.
- Use separate subscriptions or management groups for production and non-production.
- Use GitHub OIDC or Azure DevOps workload federation rather than client secrets.
- Add Azure Policy and deployment what-if checks to the release process.

## Cost warning

The development defaults use small resources. The production parameter file enables larger PostgreSQL compute and zone-redundant high availability, which materially increases cost. Review Azure pricing before deployment.
