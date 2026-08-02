# Serviqora Service Cloud

**Service operations, intelligently unified.**

Serviqora Service Cloud is a multi-tenant enterprise service-management foundation for ITSM, employee service management, customer support, cloud operations, security operations, workflow automation, and future AI-assisted operations.

- Company: **Serviqora**
- Platform: **Serviqora Service Cloud**
- Suggested domain: **serviqora.com**
- Meaning: **Service + Core + Intelligence**

## Implemented vertical slice

The repository now provides a working end-to-end foundation rather than a Jira-style ticket scaffold:

- Workspace registration and organization ownership
- Tenant-scoped organization memberships, role-aware navigation, and member administration
- Revocable, rotating refresh sessions stored server-side
- Service projects and automatically provisioned request types
- Customer request portal
- Agent request queue and dashboard
- Controlled request workflow transitions
- Public replies, customer-safe privacy filtering, and private internal notes
- Priority-based response targets and first-response tracking
- Transaction-safe request numbering
- Audit-event history
- Alembic database migrations
- Docker Compose development environment
- Azure-first production infrastructure using Bicep
- Azure Container Apps deployment workflow and migration job
- Kubernetes reference manifests for a possible later AKS path
- Backend API tests and CI workflow

## Product modules

| Module | Repository status |
|---|---|
| Serviqora Request | Working MVP foundation |
| Serviqora Incident | Domain and UI portfolio foundation |
| Serviqora Change | Roadmap |
| Serviqora Assets | Roadmap |
| Serviqora Automate | Event and audit foundation |
| Serviqora AI | Roadmap |
| Serviqora Knowledge | Roadmap |
| Serviqora Status | Roadmap |

## Architecture

- Frontend: React, TypeScript, Vite, Tailwind CSS, React Query, Redux Toolkit
- API: FastAPI, SQLAlchemy 2, Pydantic 2, Alembic
- Database: PostgreSQL
- Authentication: short-lived HMAC-signed access tokens and rotating server-side refresh sessions
- Local deployment: Docker Compose
- Primary cloud deployment: Microsoft Azure using Azure Container Apps and Azure Database for PostgreSQL Flexible Server
- Infrastructure as code: Azure Bicep
- Alternative reference: Kubernetes manifests for a possible later AKS deployment

The system is intentionally a modular monolith. Extract services only when scale, reliability boundaries, or team ownership justify it.

## Documentation map

- Complete tools and frameworks: `docs/TECHNOLOGY-STACK.md`
- Azure deployment instructions: `docs/AZURE-DEPLOYMENT-GUIDE.md`
- Azure infrastructure code: `infrastructure/azure/`
- Mermaid diagrams: `design-docs/05-PHASE1-MERMAID-DIAGRAMS.md` and `design-docs/mermaid/*.mmd`
- Revision report: `docs/REVISION-2.1-REPORT.md`

## Quick start with Docker

```bash
cp backend/.env.example backend/.env
export SECRET_KEY="replace-with-a-random-secret-of-at-least-32-characters"
docker compose up --build
```

For detailed local Compose behavior, expected images/containers, and healthcheck guidance, see `docs/DOCKER-COMPOSE-REFERENCE.md`.

Open:

- Web application: `http://localhost:8080`
- API documentation: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`

## Local development

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

### Frontend

```bash
cd frontend
npm ci
cp .env.example .env
npm run dev
```

## Validation

```bash
cd backend
pytest

cd ../frontend
npm run build
npm run lint
```

## Security notes

Never commit `.env` files, access tokens, database files, or real Kubernetes secrets. Rotate any secret that was previously committed. Production deployments should use a managed PostgreSQL service, TLS, an external secret manager, centralized logs, metrics, traces, backups, and tested disaster recovery.

See `SECURITY.md`, `docs/IMPLEMENTATION_REPORT.md`, `docs/TECHNOLOGY-STACK.md`, `docs/AZURE-DEPLOYMENT-GUIDE.md`, and `docs/ROADMAP.md` for the detailed design and remaining work.

- `docs/VS-CODE-COPILOT-CLAUDE-WORKFLOW.md`: VS Code, GitHub Copilot, Claude, validation, branching, and development workflow
