# Azure cloud architecture

Serviqora Service Cloud is Azure-first for production. The application remains portable at the source-code level, but the supported infrastructure-as-code path uses Microsoft Azure.

## Phase 1 topology

```mermaid
flowchart LR
    User[Customer or Agent Browser]
    Web[Serviqora Web on Azure Container Apps]
    API[Serviqora FastAPI Internal Container App]
    DB[(Azure Database for PostgreSQL Flexible Server)]
    KV[Azure Key Vault]
    Blob[Azure Blob Storage]
    ACR[Azure Container Registry]
    Monitor[Application Insights and Log Analytics]

    User -->|HTTPS| Web
    Web -->|Internal HTTPS| API
    API -->|Private network| DB
    API -->|Managed identity| KV
    API -->|Managed identity| Blob
    Web -. image pull .-> ACR
    API -. image pull .-> ACR
    Web --> Monitor
    API --> Monitor
```

## Selected Azure services

- Azure Container Apps for the React/Nginx frontend and FastAPI backend
- Azure Container Apps Job for Alembic migrations
- Azure Container Registry for private images and cloud builds
- Azure Database for PostgreSQL Flexible Server for relational persistence
- Azure Key Vault for the database URL and application signing secret
- User-assigned managed identity for ACR, Key Vault, and Blob Storage access
- Azure Blob Storage as the attachment-storage foundation
- Log Analytics and Application Insights for observability
- Azure Virtual Network and private DNS for private PostgreSQL connectivity
- Azure Bicep for infrastructure as code

## Security boundaries

- The web Container App is internet-facing through HTTPS ingress.
- The API Container App uses internal ingress and is reached through Nginx.
- PostgreSQL public access is disabled.
- Secrets are referenced from Key Vault and are not embedded in container images.
- Workloads pull from ACR using managed identity.
- Storage access is granted through Azure RBAC rather than account keys.

## Why not AWS

The previous generic cloud description did not commit to a provider. This repository now commits to Azure for the deployment baseline. No AWS infrastructure is required. The Kubernetes files remain a generic reference for a possible AKS or other Kubernetes deployment, but the recommended first production path is Azure Container Apps.

## Later production layers

Add Azure Front Door Premium with WAF, custom domains, private endpoints for Key Vault and Storage, Microsoft Entra authentication for PostgreSQL, Service Bus for asynchronous automation, and Azure OpenAI or Microsoft Foundry only when the related product modules are implemented.

See `infrastructure/azure/README.md`, `docs/TECHNOLOGY-STACK.md`, and `docs/AZURE-DEPLOYMENT-GUIDE.md`.
