# Master development sequence: Phase 0 through Phase 8

## 1. Purpose

This is the authoritative implementation sequence for Serviqora Service Cloud. It replaces the earlier short roadmap. It separates:

- **Product implementation** from **learning exercises**.
- **Azure Container Apps production deployment** from **local Kubernetes learning**.
- **Implemented code** from **planned work**.
- **mandatory gates** from optional enhancements.

The sequence is designed so a developer, architect, or GitHub Copilot/Claude agent can execute one controlled branch at a time.

## 2. Product and platform direction

- Company: Serviqora
- Product: Serviqora Service Cloud
- Tagline: Service operations, intelligently unified.
- Architecture: modular monolith first
- Backend: Python 3.12, FastAPI, SQLAlchemy async, Pydantic, Alembic
- Frontend: React, TypeScript, Vite, Tailwind, TanStack React Query, Redux Toolkit
- Database: PostgreSQL
- Local containers: Podman Compose or Docker Compose
- Local Kubernetes learning: Podman Desktop + Kind + kubectl + Kustomize + Helm
- Primary production platform: Azure Container Apps
- Optional future platform: AKS, only after an approved architecture decision record

## 3. Complete phase sequence

```text
Phase 0   Local baseline, Git, CI, documentation, and developer workflow
   |
Phase 1   Stabilize the current Serviqora Request foundation
   |
Phase 1.5 Local Kubernetes learning with Podman Desktop and Kind
   |
Phase 2   Production-mature Serviqora Request and Azure development deployment
   |
Phase 3   Incident, Problem, Change, and Service Catalog
   |
Phase 4   Knowledge and Assets/CMDB
   |
Phase 5   Automation, integrations, observability, on-call, and Status
   |
Phase 6   AI and AIOps with governance and evaluation
   |
Phase 7   Enterprise SaaS, security, reliability, compliance, and commercial readiness
   |
Phase 8   Container Apps hardening and optional production AKS evolution
```

## 4. Status legend

| Status | Meaning |
|---|---|
| Implemented | Code, migration, API, UI, tests, and documentation exist |
| Foundation | Working capability exists but production hardening remains |
| Playbook supplied | Step-by-step instructions exist; feature is not implemented |
| Optional | Perform only when the stated decision criteria are satisfied |

## 5. Current status by phase

| Phase | Status | Current repository evidence |
|---|---|---|
| 0 | Playbook supplied | Compose, CI, Bicep, environment examples, validation commands |
| 1 | Foundation | Organizations, memberships, roles, service projects, request types, requests, workflow, comments, audit, sessions |
| 1.5 | Playbook and lab assets supplied | `k8s/base`, `k8s/overlays/local-kind`, `scripts/kubernetes` |
| 2 | Playbook supplied | No production attachments, dynamic forms, full SLA engine, email channel, advanced queues, or Azure validation yet |
| 3 | Playbook supplied | Incident/Problem/Change/Catalog are not implemented |
| 4 | Playbook supplied | Knowledge and Assets are not implemented |
| 5 | Playbook supplied | Automation engine, connectors, on-call, and Status are not implemented |
| 6 | Playbook supplied | AI provider, retrieval, evaluation, and AIOps are not implemented |
| 7 | Playbook supplied | SSO/SCIM, subscription control plane, compliance controls, and DR program are not implemented |
| 8 | Optional playbook | Azure Container Apps is primary; AKS is not approved or implemented |

## 6. Branch and pull-request policy

Use one branch per independently reviewable work item.

```powershell
git switch main
git pull
git switch -c feat/phase-2-attachments
```

Recommended prefixes:

- `chore/` environment, documentation, or maintenance
- `test/` test-only changes
- `feat/` product features
- `fix/` defects
- `infra/` Azure, Kubernetes, GitHub Actions, or deployment
- `security/` authentication, authorization, secrets, or security controls

Before committing:

```powershell
git status
git diff --check
git diff
```

Suggested commit sequence for a database-backed feature:

```text
1. feat: add domain model and migration
2. feat: add service and API contracts
3. feat: add frontend experience
4. test: add authorization and end-to-end coverage
5. docs: update implementation and operations guides
```

## 7. Universal implementation workflow

Every feature in Phases 1-8 follows this order:

1. Read the phase guide and dependency map.
2. Create a branch.
3. Write or update the ADR if the design introduces a material architectural choice.
4. Define acceptance criteria.
5. Define tenant and authorization rules.
6. Design the database change.
7. Create the Alembic migration.
8. Implement backend domain/service logic.
9. Implement API schemas and routes.
10. Implement frontend API client, query hooks, pages, and role-aware controls.
11. Add unit, integration, cross-tenant, negative authorization, and browser tests.
12. Update telemetry and audit events.
13. Update API contract and implementation status.
14. Run local validation.
15. Run container validation.
16. Run CI.
17. Perform manual GUI acceptance testing.
18. Review security and rollback.
19. Create a pull request.
20. Merge only after all phase-specific gates pass.

## 8. Universal commands

### Backend

```powershell
Set-Location backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
alembic upgrade head
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app
```

### Frontend

```powershell
Set-Location frontend
npm ci
npm run lint
npm run build
```

### Containers

```powershell
Set-Location <repository-root>
podman compose config
podman compose up --build -d
podman compose ps
podman compose logs --tail 200 backend
```

### Kubernetes

```powershell
kubectl kustomize k8s/base
kubectl get all -n serviqora
```

### Azure Bicep

```powershell
az bicep build --file infrastructure/azure/bootstrap.bicep
az bicep build --file infrastructure/azure/workload.bicep
```

## 9. GUI checkpoints used throughout the guides

### VS Code

- Explorer: confirm the repository root is open.
- Source Control: review every changed file before staging.
- Copilot Chat: use Plan mode before Agent mode for multi-file work.
- Terminal: run commands yourself after the agent reports success.
- Problems: resolve TypeScript, Python, YAML, and Bicep diagnostics.
- Testing: run backend/frontend tests when the extensions expose them.

### GitHub

- Pull requests: review Files changed, checks, and conversation.
- Actions: inspect CI and Azure deployment workflow logs.
- Settings > Environments: configure `dev`, `test`, `stage`, and `prod` protections.
- Settings > Secrets and variables > Actions: store only approved deployment secrets and variables.
- Security: enable code scanning, secret scanning, dependency alerts, and branch protection when available.

### Podman Desktop

- Containers: verify Compose services and logs.
- Images: inspect locally built frontend/backend images.
- Settings > Resources > Kind: create and manage the local cluster.
- Kubernetes context: select `kind-serviqora-local`.
- Kubernetes resources: inspect pods, deployments, services, ConfigMaps, PVCs, Jobs, and events.

### Azure portal

- Resource groups: verify resources and deployment history.
- Container Apps: verify revisions, replicas, ingress, environment variables, secrets, logs, and metrics.
- PostgreSQL Flexible Server: verify networking, backups, compute, and connection state.
- Key Vault: verify RBAC, secrets, soft delete, and purge protection.
- Application Insights: inspect failures, performance, logs, and application map.
- Cost Management: budgets and cost analysis.

## 10. Phase gate summary

| Gate | Must be true before the next phase |
|---|---|
| Phase 0 | Local stack runs; tests/build/CI are green; secrets are clean |
| Phase 1 | Tenant isolation, authorization, API errors, pagination, PostgreSQL integration, and browser tests pass |
| Phase 1.5 | Local Kubernetes deployment, persistence, migration, self-healing, scaling, rollout, rollback, probes, and basic troubleshooting are demonstrated |
| Phase 2 | Request is production-mature and a validated Azure dev environment exists |
| Phase 3 | Request, Incident, Problem, Change, and Catalog are linked and tested |
| Phase 4 | Knowledge and Assets provide governed, searchable operational context |
| Phase 5 | Automation and integrations are durable; telemetry and Status are operational |
| Phase 6 | AI features are evaluated, explainable, tenant-safe, and optional |
| Phase 7 | Enterprise identity, control plane, security, resilience, and compliance controls are operational |
| Phase 8 | AKS is adopted only if the ADR proves a business and technical need |

## 11. Cost and environment policy

Use separate environments and avoid production-sized resources during learning.

| Environment | Purpose | Default platform |
|---|---|---|
| Local Compose | fastest development | Podman/Docker |
| Local Kind | Kubernetes learning | Podman Desktop + Kind |
| Azure dev | shared integration | Container Apps |
| Azure test | automated system testing | Container Apps |
| Azure stage | production-like validation | Container Apps |
| Azure prod | customer workload | Container Apps unless Phase 8 approves AKS |

Always create Azure budgets and delete unused learning resource groups.

## 12. Official references

- GitHub Copilot repository instructions: https://docs.github.com/copilot/how-tos/configure-custom-instructions/add-repository-instructions
- Podman Desktop Kind: https://podman-desktop.io/docs/kind
- Podman Desktop cluster creation: https://podman-desktop.io/docs/kind/creating-a-kind-cluster
- Kubernetes Kustomize: https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/
- Azure Container Apps portal quickstart: https://learn.microsoft.com/azure/container-apps/quickstart-portal
- Bicep with GitHub Actions: https://learn.microsoft.com/azure/azure-resource-manager/bicep/deploy-github-actions
