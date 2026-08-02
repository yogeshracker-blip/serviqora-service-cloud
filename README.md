# Serviqora Service Cloud

**Service operations, intelligently unified.**

Serviqora Service Cloud is an Azure-first, multi-tenant enterprise service-management platform for IT service management, employee service management, customer support, cloud operations, security operations, workflow automation, and future AI-assisted operations.

- Company: **Serviqora**
- Platform: **Serviqora Service Cloud**
- Suggested domain: **serviqora.com**
- Meaning: **Service + Core + Intelligence**

## Where the project is now

The repository contains a working **Serviqora Request MVP foundation**: organizations, roles, secure sessions, service projects, request types, portal submission, agent queues, workflow transitions, public replies, internal notes, audit history, simple response targets, PostgreSQL migrations, Docker Compose, CI, and an Azure Container Apps infrastructure baseline.

It is **not yet a complete Jira Service Management or ServiceNow competitor**. Incident, Problem, Change, Knowledge, Assets/CMDB, automation execution, on-call, status pages, AI, enterprise identity, billing, and compliance capabilities remain planned work.

## Complete development sequence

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

### Plain-language interpretation

Think of the programme as building a service-operations company in layers:

1. **Phase 0 prepares the workshop.** All tools, builds, tests, and source control must work before feature development.
2. **Phase 1 proves the basic service-desk journey.** A customer submits a request and an agent securely resolves it.
3. **Phase 2 makes the service desk production-ready.** It adds teams, real SLAs, attachments, email, search, approvals, and reporting.
4. **Phases 3–5 broaden the platform.** They add ITSM processes, knowledge, assets, automation, alerts, on-call, and status communication.
5. **Phase 6 adds governed AI.** AI is introduced only after reliable workflows and data exist.
6. **Phase 7 makes it an enterprise SaaS business.** Identity, billing, compliance, resilience, and customer operations are completed.
7. **Phase 8 is optional.** AKS is adopted only if Azure Container Apps can no longer meet a demonstrated requirement.

## Immediate next action

Complete **Phase 0**, then close the remaining Phase 1 validation gates. Do not start AKS or broad advanced-module work yet.

```text
Open repository in VS Code
-> establish Git baseline
-> run Docker Compose
-> validate backend tests, Ruff, mypy
-> validate npm install, lint, build
-> perform browser journey testing
-> fix only baseline defects
-> merge through a reviewed pull request
-> begin Phase 2 in small branches
```

## Product modules and target phases

| Product area | Target phase | Current status |
|---|---:|---|
| Serviqora Request | 1–2 | MVP foundation implemented; production maturity planned |
| Serviqora Incident | 3 | Planned |
| Serviqora Problem | 3 | Planned domain capability |
| Serviqora Change | 3 | Planned |
| Service Catalog | 3 | Planned |
| Serviqora Knowledge | 4 | Planned |
| Serviqora Assets / CMDB | 4 | Planned |
| Serviqora Automate | 5 | Audit/event foundations exist; execution engine planned |
| On-call and alert operations | 5 | Planned |
| Serviqora Status | 5 | Planned |
| Serviqora AI / AIOps | 6 | Planned |
| Enterprise SaaS controls | 7 | Planned |
| AKS deployment | 8 | Optional and decision-gated |

## Architecture summary

- Frontend: React, TypeScript, Vite, Tailwind CSS, TanStack React Query, Redux Toolkit
- Backend: Python, FastAPI, SQLAlchemy 2, Pydantic 2, Alembic
- Database: PostgreSQL
- Local environment: Docker Compose
- Primary Azure compute: Azure Container Apps
- Azure data and security: Azure Database for PostgreSQL, Key Vault, managed identity, Blob Storage
- Observability: Log Analytics and Application Insights
- Infrastructure as code: Bicep
- Architectural style: modular monolith first; extract services only with evidence
- Kubernetes: retained as a later AKS reference, not the primary path

## Documentation map

| Document | Purpose |
|---|---|
| `docs/COMPLETE-PROJECT-DEVELOPMENT-ROADMAP.md` | Master phase-by-phase programme in detailed, layman-friendly form |
| `Project-docs/PRD.md` | Product requirements, users, scope, success measures, and phased releases |
| `Project-docs/DEVELOPMENT_PLAN.md` | Engineering work sequence, gates, branches, and delivery rules |
| `docs/ROADMAP.md` | Module-to-phase feature map |
| `docs/IMPLEMENTATION_REPORT.md` | Evidence-based separation of implemented, partial, planned, and optional work |
| `docs/TECHNOLOGY-STACK.md` | Tool explanations and technology additions by phase |
| `docs/AZURE-DEPLOYMENT-GUIDE.md` | Local-to-production Azure deployment sequence |
| `infrastructure/azure/README.md` | Bicep deployment baseline and future infrastructure increments |
| `k8s/README.md` | AKS decision criteria and optional migration approach |
| `docs/REVISION-3.0-REPORT.md` | Documentation changes, decisions, and traceability |

## Local quick start

```bash
cp backend/.env.example backend/.env
export SECRET_KEY="replace-with-a-random-secret-of-at-least-32-characters"
docker compose up --build
```

Open:

- Web application: `http://localhost:8080`
- API documentation: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`

## Validation baseline

```bash
cd backend
pytest
ruff check .
mypy app

cd ../frontend
npm ci
npm run lint
npm run build
```

Never mark a phase complete only because files exist. A phase closes only when its acceptance criteria, security tests, migration tests, documentation, and operational checks pass.

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
