# Changelog

## 2.0.0 - Serviqora Service Cloud foundation

### Added

- Complete Serviqora branding and product-module portfolio.
- Multi-tenant organizations and role-based memberships.
- Owner/admin member administration for registered accounts.
- Service projects, templates, request types, and portal provisioning.
- Customer request submission, role-aware request listing, and request detail.
- Controlled workflow transitions, public replies, private internal notes, and audit history.
- Transaction-safe request numbering.
- Priority-based response targets and first-response timestamps.
- Server-side refresh sessions with rotation, revocation, and reuse detection.
- Alembic schema migration, Docker Compose, Kubernetes baseline, CI, and API tests.

### Changed

- Replaced the original Jira-style project/ticket model with an enterprise service-management domain.
- Replaced placeholder authenticated pages with working Serviqora workflows.
- Restricted customer visibility and controls across both API and interface.

### Removed

- Tracked local secrets, development database, Git metadata, local virtual environment, and generated artifacts from the distributable project.

## 2.1.0 - Azure architecture and documentation correction

### Added

- Azure-first deployment architecture based on Azure Container Apps.
- Azure Bicep templates for platform resources and application workloads.
- Linux Bash and Windows PowerShell deployment scripts.
- GitHub Actions workflow using Microsoft Entra OIDC authentication.
- Azure Database for PostgreSQL Flexible Server with private VNet connectivity.
- Azure Container Registry, Key Vault, managed identity, Blob Storage, Log Analytics, and Application Insights resources.
- Complete technology-stack inventory covering Node.js, React, TypeScript, Python, FastAPI, SQLAlchemy, Alembic, SQL, PostgreSQL, Docker, Nginx, and Azure services.
- Raw `.mmd` files that can be pasted directly into Mermaid Live.
- Azure deployment guide and revision report.

### Changed

- Recreated the Phase 1 Mermaid document using conservative Mermaid syntax.
- Changed the recommended production target from a generic cloud/Kubernetes baseline to Microsoft Azure.
- Kept Kubernetes manifests only as an optional future AKS reference.
- Added CI validation for Bicep and the Azure deployment shell script.
- Added optional Azure Monitor OpenTelemetry initialization to the FastAPI application.

## 2.2.0 - Executable Phase 0-8 development program

### Added

- Detailed procedural guides for Phase 0, Phase 1, Phase 1.5, and Phases 2-8.
- PowerShell, VS Code, GitHub, Podman Desktop, Kubernetes, and Azure portal procedures.
- Kustomize base, local Kind overlay, development PostgreSQL component, advanced Kubernetes add-ons, and local PowerShell scripts.
- Repository and path-scoped GitHub Copilot instructions.
- Authorization matrix, test strategy, security-control matrix, definition of done, release strategy, troubleshooting guide, Copilot workflow, and prompt library.
- Implementation status and feature dependency controls.

### Changed

- Replaced the short development plan with links to the authoritative phase program.
- Reworked the README documentation map and start sequence.
- Preserved previous flat Kubernetes manifests under `k8s/legacy-flat/` and made the Kustomize layout the supported learning path.
- Kept Azure Container Apps as the initial production platform and AKS as a decision-gated Phase 8 option.
- Corrected invalid `str, enum.StrEnum` multiple inheritance in four backend enums so the API test suite can start on supported Python versions.
- Added CI rendering for the Kubernetes Kustomize base/local overlay and PowerShell syntax parsing.
