# Serviqora Service Cloud repository instructions

Serviqora Service Cloud is an Azure-first, multi-tenant enterprise service-management platform. The current repository implements a modular-monolith foundation for Serviqora Request. Future modules must be added incrementally and must not be described as implemented until code, migration, tests, UI, and documentation exist.

## Architecture

- Backend: Python 3.12, FastAPI, SQLAlchemy 2 async, Pydantic 2, Alembic, PostgreSQL.
- Frontend: React 18, TypeScript, Vite, Tailwind CSS, TanStack React Query, Redux Toolkit.
- Local runtime: Docker Compose or Podman Compose.
- Local Kubernetes learning: Podman Desktop plus Kind, Kustomize, and later Helm.
- Primary production platform: Azure Container Apps, Azure Database for PostgreSQL Flexible Server, Azure Key Vault, Azure Container Registry, Blob Storage, Application Insights, Log Analytics, and Bicep.
- AKS is an optional Phase 8 platform decision, not the default production target.
- Prefer a modular monolith until scale, reliability isolation, or team ownership provides a documented reason to extract a service.

## Non-negotiable engineering rules

- Scope every tenant-owned table, query, cache key, event, file, background job, and log context to an organization.
- Never authorize access from an organization ID supplied by the browser alone. Resolve and verify membership server-side.
- Customers must never receive internal notes, agent-only fields, secrets, or cross-tenant data.
- Every schema change requires an Alembic migration and migration tests.
- Every authorization change requires positive and negative tests.
- Use transaction-safe counters, idempotency, and explicit state-transition validation.
- Use a transactional outbox before asynchronous integrations or automation.
- Do not commit .env files, generated secret files, credentials, database files, access tokens, private keys, or kubeconfig files.
- Do not silently upgrade major dependencies or introduce a new framework without an ADR.
- Do not create placeholders and claim a module is complete.
- Update API contracts, implementation status, phase documentation, and security notes when behavior changes.

## Required checks

Backend:

```text
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app
alembic upgrade head
```

Frontend:

```text
npm ci
npm run lint
npm run build
```

Infrastructure and deployment:

```text
az bicep build --file infrastructure/azure/bootstrap.bicep
az bicep build --file infrastructure/azure/workload.bicep
kubectl kustomize k8s/base
```

Before finishing any task, report the exact files changed, migrations added, tests added, commands executed, results, security impact, known limitations, and rollback procedure.
