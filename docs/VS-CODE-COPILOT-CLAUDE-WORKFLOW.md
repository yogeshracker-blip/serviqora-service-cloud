# Serviqora Development Workflow in VS Code with GitHub Copilot and Claude

**Project:** Serviqora Service Cloud  
**Purpose:** Local setup, repository validation, safe AI-assisted development, testing, and Azure deployment preparation  
**Audience:** Developers learning or extending Serviqora in Visual Studio Code  
**Last reviewed:** July 27, 2026

---

## 1. Recommended working model

Use **GitHub Copilot inside Visual Studio Code** and select an available **Claude Sonnet** model for repository analysis, planning, debugging, and coordinated multi-file changes.

Use the following operating pattern:

1. Use **Plan mode** for analysis and implementation design.
2. Review the proposed plan and affected files.
3. Use **Agent mode** only for a small, clearly defined task.
4. Review every diff before accepting it.
5. Run the relevant tests and builds manually.
6. Commit the task on its own Git branch.

Do not give an AI agent one broad instruction such as “build the complete Jira competitor.” Break work into reviewable increments with explicit acceptance criteria.

---

## 2. Required workstation tools

Install or confirm the following tools on Windows:

| Tool | Purpose |
|---|---|
| Visual Studio Code | Main editor and agent interface |
| Git | Version control and rollback |
| Docker Desktop | Local PostgreSQL, backend, and frontend containers |
| WSL 2 | Recommended Docker Desktop backend on Windows |
| Node.js 22 LTS | Frontend development and Vite builds |
| Python 3.12 | FastAPI backend development and tests |
| GitHub Copilot | AI-assisted planning and implementation |
| Azure CLI | Azure authentication and deployment |

### Recommended VS Code extensions

- GitHub Copilot
- Python
- Pylance
- Docker
- ESLint
- Tailwind CSS IntelliSense
- Bicep
- Azure Container Apps
- Azure Resources
- GitHub Actions

---

## 3. Extract and open the repository correctly

Extract the project to a stable development location, for example:

```text
C:\Projects\serviqora-service-cloud
```

Open PowerShell:

```powershell
cd C:\Projects\serviqora-service-cloud
code .
```

Open the **repository root**, not only the `frontend` or `backend` folder. The Explorer should show at least:

```text
backend/
frontend/
infrastructure/
design-docs/
docs/
docker-compose.yml
README.md
```

This allows Copilot or Claude to understand the full application, including code, tests, infrastructure, and documentation.

---

## 4. Establish Git history before making changes

Create a private GitHub repository, then initialize the local project:

```powershell
git init
git branch -M main
git add .
git commit -m "chore: import Serviqora Service Cloud baseline"
```

Connect the remote repository:

```powershell
git remote add origin https://github.com/YOUR-USERNAME/serviqora-service-cloud.git
git push -u origin main
```

Create a working branch:

```powershell
git checkout -b chore/local-baseline
```

### Branch rule

Never allow an AI agent to work directly on `main`.

Recommended branch naming:

```text
chore/local-baseline
test/frontend-e2e
test/postgres-integration
feat/request-attachments
feat/request-search
feat/email-notifications
feat/sla-calendars
feat/workflow-administration
infra/azure-dev
```

---

## 5. Add permanent repository instructions for Copilot

Create:

```text
.github/copilot-instructions.md
```

Use the following content:

```markdown
# Serviqora Service Cloud Development Instructions

Serviqora Service Cloud is an Azure-first, multi-tenant enterprise service-management platform.

## Architecture

- Use a modular monolith unless extraction into a service is explicitly approved.
- Backend: Python 3.12, FastAPI, SQLAlchemy 2 async, Pydantic 2, and Alembic.
- Frontend: React, TypeScript, Vite, Tailwind CSS, TanStack React Query, and Redux Toolkit.
- Database: PostgreSQL.
- Infrastructure: Azure Container Apps, Azure Database for PostgreSQL, Azure Key Vault, Azure Container Registry, Blob Storage, Application Insights, and Bicep.
- Docker Compose is the supported local-development environment.

## Mandatory engineering rules

- Every tenant-owned database record must be scoped to an organization.
- Never trust organization IDs supplied by the frontend without authorization validation.
- Every database schema change requires an Alembic migration.
- Every authorization change requires positive and negative tests.
- Customers must never receive internal comments or agent-only data.
- Public comments and internal notes must remain strictly separated.
- Do not commit secrets, credentials, local databases, `.env` files, or generated tokens.
- Do not silently introduce major dependency upgrades.
- Do not create placeholder functionality and present it as implemented.
- Prefer typed request and response contracts.
- Preserve API backward compatibility unless a breaking change is explicitly approved.
- Add pagination to potentially unbounded list endpoints.
- Use transaction-safe database operations for counters and state transitions.
- Update relevant documentation when architecture, APIs, infrastructure, or setup changes.

## Required verification

Before completing a task, run the relevant checks.

Backend:
- `pytest`
- `ruff check .`
- `mypy app`

Frontend:
- `npm run lint`
- `npm run build`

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
```

Commit it:

```powershell
git add .github/copilot-instructions.md
git commit -m "chore: add Copilot repository instructions"
```

---

## 6. Configure Copilot and Claude in VS Code

Open Copilot Chat from the Copilot icon or with the configured keyboard shortcut.

For substantial work, select:

- **Mode:** Plan
- **Model:** Latest available Claude Sonnet model
- **Context:** Entire workspace or repository

Use Claude for:

- Repository onboarding
- Architecture analysis
- Multi-file implementation
- Test design
- Debugging
- Controlled refactoring

Use inline Copilot completion primarily for repetitive code, small components, and local edits.

---

## 7. First repository-onboarding prompt

Use this prompt in **Plan mode** before asking the agent to modify anything:

```text
You are onboarding to the Serviqora Service Cloud repository.

Do not modify any files yet.

First read and understand these files:

- README.md
- SECURITY.md
- Project-docs/PRD.md
- Project-docs/DEVELOPMENT_PLAN.md
- docs/TECHNOLOGY-STACK.md
- docs/IMPLEMENTATION_REPORT.md
- docs/REVISION-2.1-REPORT.md
- docs/ROADMAP.md
- docs/AZURE-DEPLOYMENT-GUIDE.md
- design-docs/01-HIGH-LEVEL-DESIGN.md
- design-docs/02-SYSTEM-ARCHITECTURE.md
- design-docs/03-CLOUD-ARCHITECTURE.md
- design-docs/04-LOW-LEVEL-DESIGN.md
- design-docs/06-API-CONTRACT.md
- infrastructure/azure/README.md
- .github/copilot-instructions.md

Then inspect the backend, frontend, tests, Docker Compose files, Bicep templates, and GitHub Actions workflows.

Produce an evidence-based onboarding report containing:

1. Current implemented functionality.
2. Repository architecture and data flow.
3. Backend modules and API routes.
4. Frontend pages and routes.
5. Database entities and relationships.
6. Authentication and authorization flow.
7. Local Docker startup flow.
8. Azure deployment architecture.
9. Existing automated tests.
10. Missing capabilities and technical debt.
11. Security or tenant-isolation risks.
12. Commands that should be run to validate the repository.
13. A prioritized list of small, reviewable next tasks.

Do not implement, refactor, upgrade dependencies, or create files during this task.
Reference exact file paths and relevant symbols in your findings.
```

Review this report before allowing code changes. It should not modify the repository.

---

## 8. Start the existing application locally

The recommended first run uses Docker Compose from the repository root.

Generate a temporary local secret in PowerShell:

```powershell
$env:SECRET_KEY = py -3.12 -c "import secrets; print(secrets.token_urlsafe(48))"
```

Start the environment:

```powershell
docker compose up --build
```

Open:

```text
Website:  http://localhost:8080
API docs: http://localhost:8000/docs
Health:   http://localhost:8000/health
```

Check containers:

```powershell
docker compose ps
```

Check logs:

```powershell
docker compose logs -f backend
```

```powershell
docker compose logs -f frontend
```

Stop the application:

```powershell
docker compose down
```

Only use the following command when you intentionally want to remove the local PostgreSQL volume and all local data:

```powershell
docker compose down -v
```

---

## 9. Baseline-validation prompt for Agent mode

After manually attempting the first startup, switch to **Agent mode** and use this prompt:

```text
Work only on the current branch chore/local-baseline.

Your goal is to establish a clean, reproducible local-development baseline.

Do not add product features.
Do not redesign the architecture.
Do not perform broad dependency upgrades.
Do not change Azure resources unless a validation failure requires a minimal correction.

Perform these steps:

1. Inspect git status and confirm the working tree state.
2. Run docker compose config.
3. Build the Docker Compose services.
4. Start PostgreSQL, backend, and frontend.
5. Verify the backend health endpoint.
6. Verify that the frontend can reach the backend.
7. Run all backend tests.
8. Run Ruff.
9. Run mypy.
10. Install frontend dependencies with npm ci.
11. Run the frontend lint command.
12. Run the frontend production build.
13. Inspect browser-facing runtime errors where possible.
14. Fix only genuine baseline failures.
15. Add or update tests for every behavior changed.
16. Update documentation only when the existing instructions are incorrect.

Before changing files, provide a short execution plan.

When complete, report:

- Exact files changed
- Root cause of every failure
- Commands executed
- Test and build results
- Remaining warnings
- Changes that require manual browser validation
```

Review all changes in **Source Control → Review Changes** before accepting them.

After manual verification:

```powershell
git add .
git commit -m "chore: validate local development baseline"
git push -u origin chore/local-baseline
```

Open a pull request into `main`.

---

## 10. Backend validation without Docker

From the repository root:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

Run:

```powershell
pytest
ruff check .
mypy app
```

Run coverage:

```powershell
pytest --cov=app --cov-report=term-missing
```

Do not ask the agent to suppress a linting, typing, or test error without first identifying its root cause.

---

## 11. Frontend validation without Docker

Open another terminal:

```powershell
cd frontend
npm ci
npm run lint
npm run build
npm run dev
```

The Vite development server normally runs at:

```text
http://localhost:5173
```

The integrated Nginx-based Docker application is available at:

```text
http://localhost:8080
```

---

## 12. One task, one branch, one agent session

Use one branch and a fresh, focused chat session for each substantial task. This reduces context contamination and makes review easier.

### Poor prompt

```text
Build every remaining Serviqora module.
```

### Better prompt example: request attachments

```text
Implement request attachments for Serviqora Request.

Scope:
- Upload an attachment to a request.
- Store attachment metadata in PostgreSQL.
- Use a storage abstraction.
- Use local filesystem storage only for development.
- Prepare the abstraction for Azure Blob Storage.
- Enforce organization and request authorization.
- Customers may only access attachments belonging to requests they can access.
- Add file-size and allowed-content-type validation.
- Add an Alembic migration.
- Add backend tests.
- Add frontend upload and download UI.
- Update the API contract and documentation.

Do not implement knowledge-base attachments or general asset storage.

First produce a plan. Do not edit files until the plan has been reviewed.
```

---

## 13. Recommended development backlog

### Sprint 1: Engineering quality

1. PostgreSQL integration-test suite
2. Frontend component tests
3. Playwright end-to-end tests
4. Demo-data or seed command
5. Standard API error model
6. Pagination and filtering
7. Accessibility baseline
8. Dependency and container vulnerability scanning

### Sprint 2: Complete Serviqora Request

1. Request attachments
2. Search and advanced filtering
3. Queue configuration
4. Assignment groups
5. Email notifications
6. SLA business calendars
7. SLA pause conditions
8. Request form-field configuration
9. Workflow administration
10. Approval workflow

### Sprint 3: Azure development deployment

1. Validate Bicep compilation
2. Create an Azure development resource group
3. Configure GitHub-to-Azure OIDC
4. Provision Azure resources
5. Build and push images to Azure Container Registry
6. Run PostgreSQL migrations
7. Deploy backend and frontend Container Apps
8. Validate Application Insights telemetry
9. Configure a custom domain
10. Validate TLS and production secrets

Do not begin Azure deployment until the local baseline and CI checks are green.

---

## 14. Review checklist for every AI-generated change

Before accepting or merging a change, confirm:

- [ ] No `.env` file, password, token, secret, or local database was committed.
- [ ] Every database schema change includes an Alembic migration.
- [ ] Every organization-owned query enforces tenant isolation.
- [ ] Customers cannot access internal notes or agent-only fields.
- [ ] Authorization changes include positive and negative tests.
- [ ] Backend tests pass.
- [ ] Ruff passes.
- [ ] mypy passes or documented existing exceptions remain unchanged.
- [ ] Frontend lint passes.
- [ ] Frontend production build passes.
- [ ] Docker Compose build and startup pass.
- [ ] Documentation matches the final implementation.
- [ ] No unrelated files were changed.
- [ ] Major dependencies were not upgraded without approval.
- [ ] Placeholder screens or APIs are not represented as completed features.
- [ ] The agent reported commands executed, tests run, and known limitations.

---

## 15. Recommended daily workflow

Use this sequence for each development session:

```text
Pull latest main
→ Create a focused branch
→ Read the relevant design documents
→ Ask Claude for a plan
→ Review the plan
→ Allow a scoped implementation
→ Review the diff
→ Run tests and builds manually
→ Test the UI in a browser
→ Update documentation
→ Commit
→ Push
→ Open a pull request
→ Review security and tenant isolation
→ Merge only after CI passes
```

Useful Git commands:

```powershell
git checkout main
git pull
git checkout -b feat/example-task
```

After implementation:

```powershell
git status
git diff
git add .
git commit -m "feat: describe the completed task"
git push -u origin feat/example-task
```

---

## 16. When to use Copilot, Claude, and manual review

| Activity | Recommended method |
|---|---|
| Architecture and domain modelling | Claude Plan mode plus human review |
| Multi-file feature implementation | Claude Agent mode with narrow scope |
| Boilerplate and repetitive code | Copilot inline completion |
| Small UI adjustments | Copilot or Claude Edit mode |
| Authorization and tenant-isolation changes | Claude plus mandatory manual/security review |
| Alembic migrations | Claude may draft; developer must inspect and test |
| Debugging terminal failures | Claude using exact logs and commands |
| Browser usability testing | Manual developer validation |
| Azure production deployment | Manual approval with scripted deployment |
| Pull-request review | Human review plus AI assistance |

AI is an implementation assistant, not the final authority for security, data isolation, migrations, or production deployment.

---

## 17. Reference documentation

- VS Code agents: https://code.visualstudio.com/docs/agents/overview
- VS Code custom instructions: https://code.visualstudio.com/docs/agent-customization/custom-instructions
- GitHub Copilot setup: https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-extension
- Docker Desktop for Windows: https://docs.docker.com/desktop/setup/install/windows-install/
- Azure Container Apps from VS Code: https://learn.microsoft.com/en-us/azure/container-apps/deploy-visual-studio-code

---

## Immediate starting point

Complete these actions first:

1. Install the required tools and extensions.
2. Open the repository root in VS Code.
3. Commit the original baseline to a private Git repository.
4. Create `.github/copilot-instructions.md`.
5. Run the onboarding prompt in Plan mode.
6. Start the project with Docker Compose.
7. Use the baseline-validation prompt on `chore/local-baseline`.
8. Review the resulting report and diffs before continuing with feature development.
