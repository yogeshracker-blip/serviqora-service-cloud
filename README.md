# Serviqora Service Cloud

**Service operations, intelligently unified.**

Serviqora Service Cloud is an Azure-first, multi-tenant enterprise service-management platform foundation for ITSM, employee service management, customer support, cloud operations, security operations, workflow automation, and governed AI-assisted operations.

- Company: **Serviqora**
- Platform: **Serviqora Service Cloud**
- Suggested domain: **serviqora.com**
- Meaning: **Service + Core + Intelligence**

## Start here

The authoritative Phase 0-8 implementation program is now procedural rather than roadmap-only:

1. Read `docs/development-plan/00-MASTER-DEVELOPMENT-SEQUENCE.md`.
2. Complete `docs/development-plan/01-PHASE-0-LOCAL-BASELINE.md`.
3. Stabilize the implemented foundation with `02-PHASE-1-FOUNDATION-STABILIZATION.md`.
4. Run the Podman Desktop + Kind lab in `03-PHASE-1.5-LOCAL-KUBERNETES.md`.
5. Continue one gated phase at a time through Phase 8.

Each phase guide includes PowerShell commands, GUI navigation, expected files, schema/API/UI work, tests, security checks, troubleshooting, rollback, Copilot/Claude prompts, and a definition of done.

## Implemented vertical slice

The repository currently provides a working Serviqora Request foundation:

- Workspace registration and organization ownership
- Tenant-scoped memberships and owner/admin/agent/approver/customer roles
- Revocable rotating refresh sessions stored server-side
- Service projects and default request types
- Customer request portal and agent queue
- Controlled workflow transitions
- Public replies and agent-only internal notes
- Customer-safe privacy filtering
- Priority-based response targets and first-response tracking
- Transaction-safe request numbering
- Audit-event history
- Alembic migrations, PostgreSQL, Docker/Podman Compose
- Azure Bicep and Container Apps deployment baseline
- Local Kubernetes learning assets using Kind, Kustomize, and PowerShell scripts

Planned modules must not be represented as implemented. See `docs/IMPLEMENTATION-STATUS-MATRIX.md`.

## Technology and platform

- Frontend: React, TypeScript, Vite, Tailwind CSS, TanStack React Query, Redux Toolkit
- Backend: Python 3.12, FastAPI, SQLAlchemy 2 async, Pydantic 2, Alembic
- Database: PostgreSQL
- Local containers: Podman Compose or Docker Compose
- Local Kubernetes learning: Podman Desktop, Kind, kubectl, Kustomize; Helm is introduced after raw manifests are understood
- Primary production platform: Azure Container Apps
- Azure services: Azure Database for PostgreSQL, Key Vault, Container Registry, Blob Storage, Application Insights, Log Analytics, managed identities, private networking
- Optional future production platform: AKS only after the Phase 8 ADR proves a need

## Documentation map

### Phase-by-phase execution

- Index: `docs/development-plan/README.md`
- Master sequence: `docs/development-plan/00-MASTER-DEVELOPMENT-SEQUENCE.md`
- Phase 0 local baseline: `01-PHASE-0-LOCAL-BASELINE.md`
- Phase 1 foundation stabilization: `02-PHASE-1-FOUNDATION-STABILIZATION.md`
- Phase 1.5 local Kubernetes: `03-PHASE-1.5-LOCAL-KUBERNETES.md`
- Phase 2 Request production: `04-PHASE-2-REQUEST-PRODUCTION.md`
- Phase 3 Core ITSM: `05-PHASE-3-CORE-ITSM.md`
- Phase 4 Knowledge and Assets: `06-PHASE-4-KNOWLEDGE-ASSETS.md`
- Phase 5 Automation and Operations: `07-PHASE-5-AUTOMATION-OPERATIONS.md`
- Phase 6 AI and AIOps: `08-PHASE-6-AI-AIOPS.md`
- Phase 7 Enterprise SaaS: `09-PHASE-7-ENTERPRISE-SAAS.md`
- Phase 8 Platform and optional AKS: `10-PHASE-8-PLATFORM-AKS.md`

### Cross-cutting controls

- Current state: `docs/IMPLEMENTATION-STATUS-MATRIX.md`
- Dependency order: `docs/FEATURE-DEPENDENCY-MAP.md`
- Authorization: `docs/AUTHORIZATION-MATRIX.md`
- Testing: `docs/TEST-STRATEGY.md`
- Security controls: `docs/SECURITY-CONTROL-MATRIX.md`
- Definition of done: `docs/DEFINITION-OF-DONE.md`
- Release strategy: `docs/RELEASE-STRATEGY.md`
- Troubleshooting: `docs/TROUBLESHOOTING-GUIDE.md`
- Copilot workflow: `docs/COPILOT-CLAUDE-WORKFLOW.md`
- Prompt library: `docs/COPILOT-PROMPT-LIBRARY.md`

### Architecture and deployment

- Technology inventory: `docs/TECHNOLOGY-STACK.md`
- Azure deployment: `docs/AZURE-DEPLOYMENT-GUIDE.md`
- Azure infrastructure: `infrastructure/azure/`
- AKS decision placeholder: `infrastructure/aks/README.md`
- Local Kubernetes: `k8s/README.md`
- Mermaid diagrams: `design-docs/05-PHASE1-MERMAID-DIAGRAMS.md` and `design-docs/mermaid/*.mmd`

## Fast local start

### PowerShell with Podman

```powershell
Set-Location <repository-root>
$env:SECRET_KEY = py -3.12 -c "import secrets; print(secrets.token_urlsafe(48))"
podman compose config
podman compose up --build -d
podman compose ps
```

Open:

- Web: `http://localhost:8080`
- API documentation: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

For the complete setup, validation, GUI checks, and troubleshooting, follow Phase 0 rather than relying only on this quick start.

## Local Kubernetes quick path

After Phase 0 is green:

```powershell
.\scripts\kubernetes\create-kind-cluster.ps1
.\scripts\kubernetes\build-load-images.ps1
.\scripts\kubernetes\deploy-local.ps1
.\scripts\kubernetes\validate-local.ps1
```

Use `docs/development-plan/03-PHASE-1.5-LOCAL-KUBERNETES.md` for the full lab, including Podman Desktop GUI, self-healing, scaling, rollout, rollback, probes, PVCs, Ingress, NetworkPolicy, HPA, and cleanup.

## Security

Never commit `.env` files, access tokens, kubeconfigs, local databases, generated local Kubernetes secrets, cloud credentials, or private keys. Production deployments must use managed identity and Key Vault references wherever supported. See `SECURITY.md` and `docs/SECURITY-CONTROL-MATRIX.md`.
