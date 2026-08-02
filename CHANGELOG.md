# Changelog

## 3.0.0 - Complete phased development programme

### Added

- `docs/COMPLETE-PROJECT-DEVELOPMENT-ROADMAP.md` as the master layman-friendly and technical roadmap.
- `docs/REVISION-3.0-REPORT.md` with traceability, decisions, and current project position.
- Phase 0 developer setup and baseline validation.
- Separate phases for Request production maturity, Core ITSM, Knowledge/Assets, Automation/operations, AI/AIOps, Enterprise SaaS, and optional AKS evolution.
- Frontend, backend, database, Azure, security, testing, documentation, branch, learning, interview-value, and completion criteria for each phase.
- Environment progression from local development through Azure production.
- AKS readiness criteria and staged proof-of-concept plan.

### Changed

- Replaced the compressed four-part roadmap with a consistent nine-phase sequence across all supplied documents.
- Clarified that Phase 1 is mostly implemented but must pass Phase 0/Phase 1 closure checks.
- Defined Phase 2 as the next product-development phase.
- Clarified that Azure Container Apps remains the primary deployment target.
- Clarified that AKS is optional Phase 8 work and is not the immediate next phase.
- Expanded technology guidance to show when tools and Azure services are introduced.
- Expanded the implementation report to separate implemented, partial, planned, and optional capabilities.

### Documentation migration note

Replace the existing project documents with the revision 3.0 files in their matching paths. No application source code or database migration is changed by this documentation-only revision.

## 2.1.0 - Azure architecture and documentation correction

### Added

- Azure-first deployment architecture based on Azure Container Apps.
- Azure Bicep templates for platform resources and application workloads.
- Linux Bash and Windows PowerShell deployment scripts.
- GitHub Actions workflow using Microsoft Entra OIDC authentication.
- Azure Database for PostgreSQL Flexible Server with private VNet connectivity.
- Azure Container Registry, Key Vault, managed identity, Blob Storage, Log Analytics, and Application Insights resources.
- Complete technology-stack inventory.
- Raw Mermaid sources and Azure deployment guidance.

### Changed

- Recreated Phase 1 Mermaid documentation.
- Changed the recommended production target to Microsoft Azure.
- Kept Kubernetes manifests only as an optional future AKS reference.

## 2.0.0 - Serviqora Service Cloud foundation

### Added

- Serviqora branding and product-module portfolio.
- Multi-tenant organizations and role-based memberships.
- Service projects, request types, portal, queues, workflow, comments, internal notes, audit, and response-target foundation.
- Secure server-side refresh sessions.
- Alembic migration, Docker Compose, Kubernetes reference, CI, and API tests.

### Changed

- Replaced the original Jira-style project/ticket model with an enterprise service-management domain.
- Replaced placeholder authenticated pages with working Serviqora workflows.
- Restricted customer visibility and controls.

### Removed

- Tracked secrets, local development database, Git metadata, local virtual environment, and generated artifacts from the distributable baseline.
