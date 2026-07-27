# Azure deployment guide

## Deployment position

Serviqora Service Cloud is now designed as an **Azure-first application**. The source code remains portable because it uses containers, PostgreSQL, HTTP APIs, and open-source frameworks, but the supported production infrastructure in this repository targets Azure.

## Phase 1 Azure architecture

```text
Internet user
  -> Azure Container Apps external ingress
  -> Serviqora Web container: React static build served by Nginx
  -> Nginx /api reverse proxy
  -> Serviqora API container with internal ingress only
  -> Azure Database for PostgreSQL Flexible Server over private VNet networking

Supporting services:
  Azure Container Registry
  Azure Key Vault
  Managed Identity
  Azure Blob Storage
  Log Analytics
  Application Insights
  Azure Container Apps migration job
```

## Why both frontend and backend use Container Apps

The React frontend could be hosted on Azure Static Web Apps, but the repository already uses an Nginx container that proxies `/api` requests. Hosting both containers in one Container Apps environment gives the first release:

- Same-origin browser traffic
- An internal-only backend endpoint
- No browser dependency on the backend FQDN
- Environment-independent frontend images
- One container deployment model
- Straightforward migration to custom domains and Azure Front Door later

Azure Static Web Apps remains a valid future cost-optimization alternative if the team wants a fully static frontend hosting model.

## Network model

- The Container Apps environment is integrated with a dedicated VNet infrastructure subnet.
- PostgreSQL uses a delegated subnet.
- PostgreSQL public network access is disabled.
- A private DNS zone resolves the PostgreSQL server from the application environment.
- The FastAPI Container App uses internal ingress.
- Only the Nginx/React Container App has external ingress in Phase 1.

## Identity and secrets

A user-assigned managed identity is attached to the backend, frontend, and migration job. It receives:

- `AcrPull` on Azure Container Registry
- `Key Vault Secrets User` on Azure Key Vault
- `Storage Blob Data Contributor` on the attachment storage account

The current application database connection is supplied through a Key Vault secret. A later hardening step should use Microsoft Entra authentication to PostgreSQL so the application no longer requires a database password.

## Deployment commands

See `infrastructure/azure/README.md`. The end-to-end deployment scripts:

- Deploy platform resources using Bicep
- Build both images through Azure Container Registry Tasks
- Deploy Container Apps
- Start an Alembic migration job
- Print the public frontend URL

## Environments

Recommended resource-group separation:

```text
rg-serviqora-dev
rg-serviqora-test
rg-serviqora-stage
rg-serviqora-prod
```

For stronger enterprise isolation, put production and non-production in separate Azure subscriptions.

## Domain plan

Recommended DNS names:

```text
serviqora.com            Corporate website
app.serviqora.com        Serviqora Service Cloud application
api.serviqora.com        Optional public API endpoint later
status.serviqora.com     Serviqora Status
support.serviqora.com    Customer support portal
```

The current Phase 1 backend is internal. The frontend proxies API requests, so `api.serviqora.com` is not required initially.

## Production additions

Before a public launch, add:

1. Azure Front Door Premium and Web Application Firewall.
2. A custom domain and managed TLS certificate.
3. Azure DNS or an external DNS provider for `serviqora.com`.
4. Defender for Cloud and image vulnerability scanning.
5. Alert rules, action groups, dashboards, availability tests, and budgets.
6. PostgreSQL high availability and restore testing.
7. Private endpoints for Key Vault and Storage after deployment access is automated.
8. GitHub Actions OIDC or Azure DevOps workload identity federation.
9. Separate staging and production release approvals.
10. A tested rollback and disaster-recovery runbook.

## Future Azure services by module

| Serviqora module | Likely Azure services |
|---|---|
| Serviqora Request | Container Apps, PostgreSQL, Blob Storage, Key Vault, Azure Monitor |
| Serviqora Incident | Azure Monitor alerts, Event Grid or Service Bus, Container Apps Jobs |
| Serviqora Change | PostgreSQL workflow data, Logic Apps or internal automation engine where justified |
| Serviqora Assets | PostgreSQL initially; Azure AI Search for large-scale discovery/search later |
| Serviqora Automate | Azure Service Bus, Event Grid, Container Apps Jobs, Durable Functions where orchestration is required |
| Serviqora AI | Azure OpenAI or Microsoft Foundry, AI Search, content-safety controls, private networking |
| Serviqora Knowledge | Blob Storage, PostgreSQL metadata, Azure AI Search |
| Serviqora Status | Front Door, Container Apps or Static Web Apps, Azure Communication Services for notifications |

These future services are architectural options, not current runtime dependencies.
