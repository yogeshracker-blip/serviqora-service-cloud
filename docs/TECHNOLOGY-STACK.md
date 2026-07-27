# Serviqora technology stack

This document identifies the languages, frameworks, libraries, databases, development tools, and Azure services used by Serviqora Service Cloud.

## 1. Runtime languages

| Technology | Version or range | Where it is used | Why it is used |
|---|---:|---|---|
| Python | 3.12+ | Backend API and database migrations | Strong async ecosystem, FastAPI support, clear domain modelling, and broad AI/automation library support |
| Node.js | 22 LTS container image | Frontend dependency installation and production build | Executes npm, TypeScript compilation, Vite, ESLint, and the React build pipeline |
| TypeScript | 5.7 | Frontend source code | Adds static typing to React components, API contracts, state, and routing |
| JavaScript | Generated output | Browser runtime | TypeScript is compiled to browser-compatible JavaScript |
| SQL | Generated and managed through SQLAlchemy/Alembic | PostgreSQL queries and schema migrations | Relational data access, constraints, transactions, indexes, and reporting |
| Bash and PowerShell | Deployment scripts | Local automation and Azure deployment | Supports Linux/macOS shells and Windows PowerShell |
| Bicep | Infrastructure as code | Azure resource deployment | Native Azure declarative infrastructure language with Azure Resource Manager integration |

## 2. Frontend stack

| Tool | Version | Purpose | Current status |
|---|---:|---|---|
| React | 18.3 | Component-based browser application | Implemented |
| React DOM | 18.3 | React browser rendering | Implemented |
| React Router | 6.28 | Client-side routes and protected pages | Implemented |
| TypeScript | 5.7 | Type-safe frontend development | Implemented |
| Vite | 6.0 | Development server and optimized production build | Implemented |
| Tailwind CSS | 3.4 | Utility-first styling and responsive layouts | Implemented |
| Redux Toolkit | 2.3 | Authentication and global client state | Implemented |
| React Redux | 9.1 | React bindings for Redux | Implemented |
| TanStack React Query | 5.62 | API data fetching, caching, loading, and invalidation | Implemented |
| Axios | 1.7 | HTTP client and token refresh interceptors | Implemented |
| ESLint | 9 | Frontend static analysis | Implemented in CI |
| Nginx | 1.27 Alpine | Serves the built React files and proxies `/api` to FastAPI | Implemented for Docker and Azure Container Apps |

### Node.js clarification

Node.js is required to develop and build the frontend. The production browser does not run Node.js. The production frontend container uses Nginx to serve the static React build.

## 3. Backend stack

| Tool | Version range | Purpose | Current status |
|---|---:|---|---|
| FastAPI | 0.115 to below 1.0 | REST API framework and OpenAPI documentation | Implemented |
| Uvicorn | 0.32 to below 1.0 | ASGI production process | Implemented |
| Pydantic | 2.10 to below 3.0 | Request validation and response models | Implemented |
| Pydantic Settings | 2.6 to below 3.0 | Environment-based application configuration | Implemented |
| SQLAlchemy AsyncIO | 2.0.36 to below 3.0 | ORM, transactions, and asynchronous database access | Implemented |
| asyncpg | 0.30 to below 1.0 | Native asynchronous PostgreSQL driver | Implemented |
| Alembic | 1.14 to below 2.0 | Versioned database schema migrations | Implemented |
| python-multipart | 0.0.20 to below 1.0 | Form and multipart request parsing | Implemented |
| Azure Monitor OpenTelemetry | 1.8 to below 2.0 | Sends traces, metrics, logs, and request telemetry to Application Insights when configured | Implemented and enabled only in Azure-configured environments |

## 4. Database and data layer

### PostgreSQL

PostgreSQL is the primary relational database. It stores:

- Users and refresh sessions
- Organizations and memberships
- Service projects and request types
- Service requests and request comments
- SLA timestamps
- Audit events

Local development uses the official PostgreSQL 17 Alpine container. The Azure template defaults to Azure Database for PostgreSQL Flexible Server version 16 because Azure version availability can differ by region. The version is a Bicep parameter and can be raised after confirming support in the selected Azure region.

### SQL versus PostgreSQL

SQL is the query language. PostgreSQL is the database-management system that executes SQL and provides transactions, constraints, indexes, concurrency controls, backups, and high-availability features.

### Redis

Redis is not currently required by the implemented request-management vertical slice. It should be added only when Serviqora needs capabilities such as distributed caching, rate-limiting counters, short-lived locks, presence, or high-volume event coordination. Avoiding an unused Redis dependency reduces cost and operational complexity.

## 5. Testing and quality tools

| Tool | Purpose |
|---|---|
| pytest | Backend unit and API tests |
| pytest-asyncio | Async test support |
| pytest-cov | Backend coverage reporting |
| HTTPX | FastAPI API test client |
| aiosqlite | Fast local test database adapter |
| Ruff | Python linting and import checks |
| mypy | Strict Python static type checking foundation |
| TypeScript compiler | Frontend type validation |
| ESLint | Frontend linting |
| GitHub Actions | Automated backend and frontend validation |

A PostgreSQL integration-test job and browser end-to-end tests should be added before production release.

## 6. Local development and container tools

| Tool | Purpose |
|---|---|
| Docker Engine or Docker Desktop | Builds and runs application containers |
| Docker Compose | Runs React/Nginx, FastAPI, and PostgreSQL together locally |
| Azure CLI | Deploys and manages Azure resources |
| Azure Container Registry Tasks | Builds container images in Azure without requiring a local Docker daemon |
| Git | Source control |
| Visual Studio Code | Recommended development environment |

Podman can be used for local container work where Docker-compatible Compose support is available, but the documented cloud deployment uses Azure CLI and ACR Tasks.

## 7. Azure production services

| Application capability | Azure service | Status in repository |
|---|---|---|
| Public React web application | Azure Container Apps | Bicep implemented |
| Internal FastAPI service | Azure Container Apps | Bicep implemented |
| Database migration execution | Azure Container Apps Job | Bicep implemented |
| Container registry | Azure Container Registry | Bicep implemented |
| Managed PostgreSQL | Azure Database for PostgreSQL Flexible Server | Bicep implemented |
| Secrets | Azure Key Vault | Bicep implemented |
| Passwordless Azure resource access | User-assigned managed identity | Bicep implemented |
| Attachments storage foundation | Azure Blob Storage | Resource and RBAC implemented; attachment API remains roadmap work |
| Centralized container logs | Log Analytics Workspace | Bicep implemented |
| Application tracing and telemetry | Application Insights plus Azure Monitor OpenTelemetry | Bicep and backend integration implemented |
| Private database connectivity | Azure Virtual Network and Private DNS | Bicep implemented |
| Edge WAF and global routing | Azure Front Door Premium | Recommended production-hardening phase; not yet provisioned |
| Async event processing | Azure Service Bus and Container Apps Jobs | Future Serviqora Automate/notification phase |
| AI capabilities | Azure OpenAI or Microsoft Foundry | Future Serviqora AI phase; no AI dependency in current MVP |

## 8. Why Azure Container Apps instead of AKS initially

Azure Container Apps is the selected first production compute platform because the application is containerized but does not yet need direct Kubernetes API control. It reduces cluster administration while supporting managed ingress, revisions, autoscaling, jobs, managed identity, secrets, and VNet integration.

AKS should be evaluated later only when there is a demonstrated requirement for:

- Custom Kubernetes operators or custom resource definitions
- Advanced service mesh control
- Specialized node pools or GPU scheduling
- Complex multi-cluster platform engineering
- Kubernetes-native third-party products that cannot run on Container Apps

## 9. Explicitly not selected

- The production baseline is not based on AWS.
- Amazon ECS, EKS, RDS, S3, CloudFront, and Route 53 are not required by the included deployment.
- Kubernetes manifests are retained as a cloud-neutral reference, not as the primary Azure deployment path.
- Microservices are not required for the current product stage; the backend remains a modular monolith.
