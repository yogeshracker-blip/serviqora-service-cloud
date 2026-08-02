# Serviqora technology stack

## 1. Purpose

This document explains what each technology does, where it is used, and when additional tools may be introduced. It also prevents common misunderstandings such as treating Node.js as the production web server or treating SQL and PostgreSQL as the same thing.

## 2. Complete phase sequence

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

## 3. Core technologies in simple language

| Technology | Simple explanation | Serviqora use | Status |
|---|---|---|---|
| React | Builds the browser screens from reusable components | Portal, queues, dashboards, forms, administration | Implemented |
| TypeScript | JavaScript with type checking | Safer frontend components, API models, state, routing | Implemented |
| Node.js | Runs frontend development/build tools | `npm`, Vite, TypeScript, ESLint, production build | Implemented build dependency |
| Vite | Fast frontend development server and build tool | Local React development and optimized bundle | Implemented |
| Tailwind CSS | Utility classes for layout and styling | Responsive Serviqora UI | Implemented |
| TanStack React Query | Retrieves and caches server data | Requests, projects, members, comments | Implemented |
| Redux Toolkit | Stores selected global browser state | Authentication/session-related client state | Implemented |
| Nginx | Serves built frontend files and proxies `/api` | Docker/Azure frontend container | Implemented |
| Python | Backend programming language | API, domain logic, migrations, future automation/AI adapters | Implemented |
| FastAPI | Python web API framework | REST endpoints and OpenAPI | Implemented |
| Pydantic | Validates API input/output and settings | Contracts and configuration | Implemented |
| SQLAlchemy | Python database layer/ORM | Models, queries, transactions | Implemented |
| Alembic | Database schema version control | Upgrade/rollback migrations | Implemented |
| SQL | Language used to query relational data | Constraints, reports, migrations, troubleshooting | Used through PostgreSQL/SQLAlchemy |
| PostgreSQL | Database engine that stores and protects relational data | Users, tenancy, requests, workflow, audit, future modules | Implemented |
| Docker | Packages application and dependencies into containers | Local and Azure image builds | Implemented |
| Docker Compose | Runs several local containers together | Frontend, API, PostgreSQL | Implemented |
| Git/GitHub | Version control and collaboration | Branches, pull requests, history, CI | Implemented workflow |
| GitHub Actions | Automated validation/deployment workflow | Tests, builds, Bicep checks, Azure OIDC deployment | Implemented baseline |
| Bicep | Azure infrastructure as code | Creates Azure resources consistently | Implemented baseline |
| Azure CLI | Command-line Azure management tool | Deploys Bicep, builds images, starts jobs | Required for deployment |

## 4. Version baseline

| Technology | Documented version/range |
|---|---:|
| Python | 3.12+ |
| Node.js | 22 LTS container image |
| TypeScript | 5.7 |
| React / React DOM | 18.3 |
| React Router | 6.28 |
| Vite | 6.0 |
| Tailwind CSS | 3.4 |
| Redux Toolkit | 2.3 |
| TanStack React Query | 5.62 |
| Axios | 1.7 |
| FastAPI | 0.115 to below 1.0 |
| Uvicorn | 0.32 to below 1.0 |
| Pydantic | 2.10 to below 3.0 |
| SQLAlchemy | 2.0.36 to below 3.0 |
| asyncpg | 0.30 to below 1.0 |
| Alembic | 1.14 to below 2.0 |
| PostgreSQL local image | 17 Alpine |
| Azure PostgreSQL template default | 16, parameterized by region support |
| Nginx | 1.27 Alpine |

Versions should be changed through dedicated dependency-maintenance work, not as incidental feature edits.

## 5. Current backend stack

- FastAPI and Uvicorn for the REST API.
- Pydantic and Pydantic Settings for contracts/configuration.
- SQLAlchemy AsyncIO and asyncpg for PostgreSQL access.
- Alembic for migrations.
- Azure Monitor OpenTelemetry integration when configured.

## 6. Current frontend stack

- React, TypeScript, React Router, Vite, and Tailwind CSS.
- Redux Toolkit for selected global state.
- TanStack React Query for server state.
- Axios with authentication/refresh behavior.
- Nginx for production static serving and API proxying.

### Node.js clarification

Node.js is used to install packages, run the development server, lint, type-check, and build the React application. End users do not run Node.js in their browsers. The production frontend container serves compiled files through Nginx.

## 7. Data layer

### SQL versus PostgreSQL

- **SQL** is a language.
- **PostgreSQL** is the database-management system that executes SQL and provides transactions, constraints, indexes, concurrency, backup, and recovery capabilities.

### Redis position

Redis is not required by the documented Phase 1 vertical slice. Add it only when measured needs arise, such as distributed rate limiting, caching, short-lived locks, presence, or high-volume coordination. Do not add it merely because many web architectures include it.

## 8. Testing and quality tools

| Tool | Purpose | Phase expectation |
|---|---|---|
| pytest / pytest-asyncio | Backend tests | Phase 0–1 and every later phase |
| pytest-cov | Coverage reporting | Phase 0–1 onward |
| HTTPX | API test client | Current |
| aiosqlite | Fast unit/API test adapter | Current; supplement with PostgreSQL integration tests |
| Ruff | Python lint/import checks | Phase 0 onward |
| mypy | Python type checking | Phase 0 onward |
| TypeScript compiler | Frontend type validation | Phase 0 onward |
| ESLint | Frontend linting | Phase 0 onward |
| Playwright | Browser end-to-end tests | Add during Phase 1 closure |
| PostgreSQL test service/container | Real database behavior and concurrency | Add during Phase 1 closure |
| Load/performance tooling | Capacity and reliability validation | Phases 2 and 7 |
| Security scanners | Dependencies, containers, IaC, secrets | Phase 0 baseline; mature through Phase 7 |

## 9. Azure production baseline

| Capability | Azure service | Current status |
|---|---|---|
| Public React/Nginx container | Azure Container Apps | Bicep implemented |
| Internal FastAPI container | Azure Container Apps | Bicep implemented |
| One-time database migrations | Azure Container Apps Job | Bicep implemented |
| Container images | Azure Container Registry | Bicep implemented |
| Relational database | Azure Database for PostgreSQL Flexible Server | Bicep implemented |
| Secrets | Azure Key Vault | Bicep implemented |
| Workload access | User-assigned managed identity | Bicep implemented |
| Attachment storage foundation | Azure Blob Storage | Resource/RBAC baseline; feature planned in Phase 2 |
| Logs | Log Analytics | Bicep implemented |
| Application telemetry | Application Insights / Azure Monitor OpenTelemetry | Baseline implemented |
| Private database traffic | VNet and private DNS | Bicep implemented |

## 10. Technology additions by phase

### Phase 0–1

Use the current stack. Focus on reproducibility, testing, migrations, privacy, and tenant isolation. Avoid adding infrastructure merely for appearance.

### Phase 2

Potential additions:

- Azure Blob Storage application adapter for attachments.
- Malware-scanning integration selected through an architecture decision.
- Email provider selected through an ADR; keep a provider abstraction.
- Background worker/event mechanism if email, scanning, or reports require reliable asynchronous processing.
- Search remains PostgreSQL-first unless measured requirements justify another service.

### Phase 3

Continue with PostgreSQL and the modular monolith. Add an outbox/event-processing foundation before cross-module asynchronous behavior. Do not split each ITSM module into a microservice by default.

### Phase 4

- PostgreSQL for asset/CI and knowledge metadata initially.
- Blob Storage for article/attachment content where appropriate.
- Azure AI Search is an option only when search scale or semantic capabilities justify it.

### Phase 5

Potential Azure services already identified in the supplied architecture options:

- Azure Service Bus and/or Event Grid for durable event/integration flows.
- Container Apps Jobs for finite/background jobs.
- Durable Functions only when orchestration requirements justify it.
- Azure Monitor integrations for alert ingestion.
- Azure Communication Services or another approved provider for notifications, selected through an ADR.

### Phase 6

Potential services: Azure OpenAI or Microsoft Foundry, Azure AI Search, and content-safety controls. These are future options, not current dependencies. Model and service selection requires governance, privacy, cost, evaluation, and regional-availability review.

### Phase 7

Potential additions:

- Microsoft Entra ID for enterprise identity.
- Azure Front Door Premium/WAF for edge protection and global routing.
- Defender for Cloud, Azure Policy, budgets, advanced monitoring, and compliance evidence.
- API Management only if API product, governance, partner, or rate-plan requirements justify it.

### Phase 8

AKS may replace selected Container Apps workloads only after a formal decision. Managed PostgreSQL, Key Vault, ACR, and other Azure services can remain managed dependencies.

## 11. Explicit architecture choices

- Azure, not AWS, is the supported production baseline.
- Azure Container Apps, not AKS, is the initial compute target.
- PostgreSQL is the primary database.
- The backend remains a modular monolith until extraction has measurable benefit.
- Redis, microservices, AI services, search services, and AKS are not added before a real need exists.

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
