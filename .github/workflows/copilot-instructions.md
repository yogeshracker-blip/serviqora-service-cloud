# Serviqora Service Cloud Development Instructions

Serviqora Service Cloud is an Azure-first, multi-tenant enterprise service-management platform.

## Architecture

- Use a modular monolith unless extraction into a service is explicitly approved.
- Backend: Python 3.12, FastAPI, SQLAlchemy 2 async, Pydantic 2 and Alembic.
- Frontend: React, TypeScript, Vite, Tailwind CSS, TanStack React Query and Redux Toolkit.
- Database: PostgreSQL.
- Infrastructure: Azure Container Apps, Azure Database for PostgreSQL, Azure Key Vault, Azure Container Registry, Blob Storage, Application Insights and Bicep.
- Docker Compose is the supported local-development environment.

## Mandatory engineering rules

- Every tenant-owned database record must be scoped to an organization.
- Never trust organization IDs supplied by the frontend without authorization validation.
- Every database schema change requires an Alembic migration.
- Every authorization change requires positive and negative tests.
- Customers must never receive internal comments or agent-only data.
- Public comments and internal notes must remain strictly separated.
- Do not commit secrets, credentials, local databases, .env files or generated tokens.
- Do not silently introduce major dependency upgrades.
- Do not create placeholder functionality and present it as implemented.
- Prefer typed request and response contracts.
- Preserve API backward compatibility unless a breaking change is explicitly approved.
- Add pagination to potentially unbounded list endpoints.
- Use transaction-safe database operations for counters and state transitions.
- Update relevant documentation when architecture, APIs, infrastructure or setup changes.

## Required verification

Before completing a task, run the relevant checks:

Backend:
- pytest
- ruff check .
- mypy app

Frontend:
- npm run lint
- npm run build

Infrastructure:
- Compile Bicep templates where Azure CLI is available.
- Validate YAML workflows.
- Never deploy automatically unless explicitly requested.

Report:
- Files changed
- Tests added
- Commands executed
- Test results
- Known limitations
- Security implications