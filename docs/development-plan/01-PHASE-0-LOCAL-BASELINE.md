# Phase 0 - Local baseline, developer workflow, and validation

## 1. Objective

Prepare a Windows workstation so the current Serviqora foundation can be built, tested, run, debugged, and reviewed reproducibly before product development begins.

## 2. Outcome

At the end of this phase:

- The complete repository is in Git.
- VS Code and Copilot/Claude understand the architecture and rules.
- PostgreSQL, FastAPI, and React run locally through Podman Compose or Docker Compose.
- Backend tests, Ruff, mypy, frontend lint, and frontend build pass.
- Bicep, YAML, Mermaid, and migrations are validated.
- No real secrets, local databases, caches, or generated files are tracked.
- A pull-request workflow protects `main`.

## 3. Do not continue when

Stop and resolve the issue before Phase 1 if:

- The backend health endpoint fails.
- The frontend cannot call `/api`.
- Alembic fails.
- Tests, lint, type checking, or the frontend build fail.
- Git shows `.env`, credentials, a local database, or generated Kubernetes secrets.

## 4. Prerequisites and access

You need:

- Windows 11 or a supported Windows 10 build
- Local administrator access for installation
- GitHub account with Copilot access
- Azure subscription access for validation commands; deployment is not required in Phase 0
- Ability to run Podman Desktop or Docker Desktop

For a corporate workstation, obtain approval for virtualization, WSL, container engines, GitHub, and Azure CLI before installation.

## 5. Install tools using GUI

### 5.1 Visual Studio Code

1. Open the official Visual Studio Code download page.
2. Download the Windows x64 user installer.
3. Run the installer.
4. Select:
   - Add "Open with Code" action
   - Add to PATH
   - Register Code as an editor
5. Complete installation.
6. Open VS Code.
7. Select **Help > About** and record the installed version in your lab notes.

### 5.2 Git

1. Download Git for Windows.
2. During installation select:
   - VS Code as the default editor if offered
   - Git from the command line and third-party software
   - OpenSSH
   - Credential Manager
3. Finish installation.

### 5.3 Podman Desktop

1. Install Podman Desktop.
2. Start Podman Desktop.
3. Complete the Podman machine setup wizard.
4. In **Settings > Resources**, verify a Podman machine exists and is running.
5. Do not create the Kind cluster yet; that is Phase 1.5.

Docker Desktop can be used for Compose instead, but this guide assumes Podman Desktop because the Kubernetes lab will use Podman + Kind.

### 5.4 Python 3.12

1. Install Python 3.12 x64.
2. Select **Add python.exe to PATH**.
3. Keep the Python launcher enabled.
4. Complete installation.

### 5.5 Node.js 22 LTS

1. Install Node.js 22 LTS x64.
2. Accept npm installation.
3. Open a new PowerShell window after installation.

### 5.6 Azure CLI and Bicep

1. Install Azure CLI for Windows.
2. Open a new PowerShell window.
3. Run `az bicep install`.
4. The VS Code Bicep extension is installed in the next section.

### 5.7 kubectl, Kind, and Helm

These are installed now but used in Phase 1.5.

In Podman Desktop:

1. Open **Settings > CLI Tools**.
2. Install `kubectl` and `kind` when shown.
3. Install Helm using the official Windows package or package manager approved by your organization.

## 6. Install VS Code extensions using GUI

Open **Extensions** with `Ctrl+Shift+X` and install:

- GitHub Copilot
- GitHub Copilot Chat
- Python
- Pylance
- Docker
- Podman Desktop extension if available in your environment
- ESLint
- Tailwind CSS IntelliSense
- Bicep
- Azure Resources
- Azure Container Apps
- GitHub Actions
- YAML
- Markdown All in One

After installation:

1. Select the Accounts icon.
2. Sign in to GitHub.
3. Authorize Copilot.
4. Open Copilot Chat.
5. Confirm an approved Claude model is visible in the model picker. Model names vary by plan and policy.

## 7. Validate tools in PowerShell

Open a new PowerShell window and run:

```powershell
$PSVersionTable.PSVersion
git --version
code --version
py -3.12 --version
node --version
npm --version
podman --version
podman compose version
az version
az bicep version
kubectl version --client
kind version
helm version
```

Expected:

- Python reports 3.12.x.
- Node reports 22.x.
- Podman responds without a connection error.
- Azure CLI and Bicep return versions.
- kubectl, Kind, and Helm are found in PATH.

### Common failure: command not found

1. Close all PowerShell and VS Code windows.
2. Reopen them so PATH is reloaded.
3. Use **Settings > Apps > Installed apps** to confirm installation.
4. Inspect PATH:

```powershell
$env:Path -split ';'
```

## 8. Extract and open the repository

Use a short path to avoid Windows path-length problems:

```text
C:\Projects\serviqora-service-cloud
```

### GUI

1. Right-click the ZIP and select **Extract All**.
2. Move the extracted folder to `C:\Projects`.
3. Confirm the folder contains `backend`, `frontend`, `infrastructure`, `k8s`, `docs`, and `docker-compose.yml`.
4. In VS Code select **File > Open Folder**.
5. Select the repository root, not `backend` or `frontend` alone.
6. Select **Trust the authors** only after confirming the ZIP source.

### PowerShell

```powershell
Set-Location C:\Projects\serviqora-service-cloud
Get-ChildItem
```

## 9. Remove generated files from the imported copy

The uploaded source might contain local artifacts such as `.coverage`. Remove them before the first commit:

```powershell
Remove-Item backend\.coverage -Force -ErrorAction SilentlyContinue
Remove-Item .gitconfig -Force -ErrorAction SilentlyContinue
Get-ChildItem -Recurse -Directory -Force |
  Where-Object Name -In @('__pycache__','.pytest_cache','.mypy_cache','.ruff_cache','node_modules','.venv','dist') |
  Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
```

Verify no secret file exists:

```powershell
Get-ChildItem -Recurse -Force -File |
  Where-Object { $_.Name -match '^\.env($|\.)|secret\.env|\.pem$|\.pfx$|\.key$' }
```

Safe examples such as `.env.example` may remain.

## 10. Initialize Git and preserve the baseline

```powershell
git init
git branch -M main
git config user.name "YOUR NAME"
git config user.email "YOUR EMAIL"
git status
git add .
git commit -m "chore: import Serviqora Service Cloud baseline"
```

Create the working branch:

```powershell
git switch -c chore/phase-0-local-baseline
```

### Create the GitHub repository using GUI

1. Sign in to GitHub.
2. Select **New repository**.
3. Name: `serviqora-service-cloud`.
4. Select **Private**.
5. Do not initialize with a README, license, or `.gitignore` because the local repository already has them.
6. Select **Create repository**.
7. Copy the HTTPS repository URL.

Connect and push:

```powershell
git remote add origin https://github.com/YOUR-USER-OR-ORG/serviqora-service-cloud.git
git push -u origin main
git push -u origin chore/phase-0-local-baseline
```

## 11. Configure branch protection using GitHub GUI

After the first CI run exists:

1. Open the repository on GitHub.
2. Select **Settings > Branches** or **Settings > Rules > Rulesets**, depending on the current GitHub UI.
3. Create a rule for `main`.
4. Require pull requests.
5. Require status checks.
6. Select the backend, frontend, diagrams, and infrastructure checks.
7. Require conversation resolution.
8. Block force pushes and deletion.
9. Require at least one approval when another reviewer is available.

Do not require a check before it has run at least once; GitHub might not list it yet.

## 12. Verify Copilot repository instructions

The repository contains:

```text
.github/copilot-instructions.md
.github/instructions/backend.instructions.md
.github/instructions/frontend.instructions.md
.github/instructions/infrastructure.instructions.md
```

In VS Code:

1. Open `.github/copilot-instructions.md`.
2. Review the architecture and non-negotiable rules.
3. Open Copilot Chat.
4. Attach or reference the workspace.
5. Ask: `Summarize the repository instructions you will follow. Do not edit files.`
6. Confirm its references include the instruction file.

## 13. Run the onboarding prompt

Use Copilot Chat **Plan** mode and an approved Claude model:

```text
Read README.md, SECURITY.md, Project-docs/PRD.md,
Project-docs/DEVELOPMENT_PLAN.md, docs/IMPLEMENTATION_REPORT.md,
docs/TECHNOLOGY-STACK.md, docs/development-plan/00-MASTER-DEVELOPMENT-SEQUENCE.md,
design-docs/01-HIGH-LEVEL-DESIGN.md, design-docs/04-LOW-LEVEL-DESIGN.md,
design-docs/06-API-CONTRACT.md, docker-compose.yml, backend, frontend,
infrastructure/azure, k8s, and .github workflows.

Do not modify files. Produce a repository onboarding report containing implemented
features, routes, models, frontend pages, authentication and authorization flow,
local startup sequence, Azure architecture, tests, gaps, risks, and validation commands.
Reference exact file paths and symbols.
```

Save the report outside source control or under a clearly named review file only when needed.

## 14. Create local environment configuration

The Compose file supplies most values. Generate a strong local `SECRET_KEY` in the PowerShell process:

```powershell
$env:SECRET_KEY = py -3.12 -c "import secrets; print(secrets.token_urlsafe(48))"
$env:POSTGRES_PASSWORD = py -3.12 -c "import secrets; print(secrets.token_urlsafe(24))"
```

Do not print or commit these values in screenshots or logs.

## 15. Validate Compose before building

From the repository root:

```powershell
podman compose config
```

Expected services:

```text
postgres
backend
frontend
```

If Podman Compose is unavailable, use `docker compose config` and continue with Docker Desktop.

## 16. Build and start through Podman Compose

```powershell
podman compose up --build -d
podman compose ps
```

Expected state after health checks:

- PostgreSQL: running/healthy
- backend: running/healthy
- frontend: running

Inspect logs:

```powershell
podman compose logs --tail 200 postgres
podman compose logs --tail 200 backend
podman compose logs --tail 200 frontend
```

Follow backend logs during troubleshooting:

```powershell
podman compose logs -f backend
```

## 17. Validate through browser GUI

Open:

- `http://localhost:8080`
- `http://localhost:8000/docs`
- `http://localhost:8000/health`

### Browser acceptance flow

1. Open the registration page.
2. Register an owner and workspace.
3. Sign in.
4. Verify the dashboard loads.
5. Open Service Projects.
6. Create a test project if none exists.
7. Open the portal.
8. Submit a request.
9. Open Requests.
10. Open the new request.
11. Add a public reply.
12. Review workflow controls.
13. Open People and inspect membership administration.
14. Sign out and sign back in.

Use browser Developer Tools:

1. Press `F12`.
2. Open **Console** and confirm no uncaught application error.
3. Open **Network**.
4. Filter for `/api/`.
5. Confirm successful responses and no incorrect CORS failures.

## 18. Inspect Compose in Podman Desktop GUI

1. Open Podman Desktop.
2. Select **Containers**.
3. Locate the Compose group.
4. Open each container.
5. Inspect:
   - status
   - logs
   - ports
   - environment names without exposing values in screenshots
   - health check
   - mounted volume
6. Select **Volumes** and confirm the PostgreSQL volume exists.
7. Select **Images** and confirm frontend/backend images were built.

## 19. Run backend directly for development

Stop only the backend container while keeping PostgreSQL:

```powershell
podman compose stop backend
```

Prepare Python:

```powershell
Set-Location backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Update `backend/.env` for the Compose PostgreSQL port. PostgreSQL is not currently published to the host by default, so either:

- run backend inside Compose, or
- temporarily add `ports: ["5432:5432"]` to the PostgreSQL Compose service for local direct-backend work.

Preferred Phase 0 approach: run all services through Compose and run tests against their isolated test configuration.

Run checks:

```powershell
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app
```

Verify migration SQL without changing a database:

```powershell
$env:DATABASE_URL = "postgresql+asyncpg://serviqora:password@localhost/serviqora"
$env:SECRET_KEY = "phase-zero-validation-secret-at-least-32-characters"
alembic upgrade head --sql | Out-File ..\reports\migration.sql -Encoding utf8
```

Create the `reports` directory first if needed. It is ignored by Git.

## 20. Run frontend directly

In a new PowerShell terminal:

```powershell
Set-Location frontend
npm ci
Copy-Item .env.example .env
npm run lint
npm run build
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`.

For direct Vite development, confirm `frontend/.env` uses:

```text
VITE_API_URL=http://127.0.0.1:8000
```

The backend must permit this origin through `BACKEND_CORS_ORIGINS`.

## 21. Validate Bicep

```powershell
Set-Location <repository-root>
az bicep build --file infrastructure/azure/bootstrap.bicep
az bicep build --file infrastructure/azure/workload.bicep
```

Delete generated ARM JSON files if `az bicep build` created them and they are not intended for source control.

Inspect diagnostics in VS Code:

1. Open each `.bicep` file.
2. Open **View > Problems**.
3. Resolve errors; review warnings rather than blindly suppressing them.

## 22. Validate Mermaid

The raw files are under `design-docs/mermaid`.

Using Mermaid Live:

1. Open https://mermaid.live/.
2. Open one `.mmd` file in VS Code.
3. Copy only the Mermaid source.
4. Paste it into Mermaid Live.
5. Confirm the diagram renders.

CI also renders every `.mmd` file.

## 23. Run CI through GitHub GUI

1. Commit and push the branch.
2. Open GitHub.
3. Select **Actions**.
4. Open **Serviqora CI**.
5. Verify jobs:
   - backend
   - frontend
   - diagrams
   - infrastructure
6. Open failed steps and read the complete log.
7. Reproduce failures locally before asking Copilot to fix them.

Commit Phase 0 support changes:

```powershell
git add .
git commit -m "chore: establish Phase 0 development baseline"
git push
```

Create a pull request to `main`.

## 24. Security verification

Run:

```powershell
git ls-files | Select-String -Pattern '\.env$|\.coverage$|\.db$|\.sqlite|secret\.env|\.pem$|\.pfx$|\.key$'
git grep -n -I -E 'BEGIN (RSA|OPENSSH|EC|PRIVATE) KEY|password\s*=\s*[^$<{]' -- .
```

Review matches; examples and documentation placeholders are allowed, real secrets are not.

## 25. Troubleshooting

### Podman machine unavailable

```powershell
podman machine list
podman machine start
podman info
```

### Port already in use

```powershell
Get-NetTCPConnection -LocalPort 8080,8000,5432 -ErrorAction SilentlyContinue |
  Select-Object LocalPort,State,OwningProcess
Get-Process -Id <PID>
```

Stop the conflicting process or change the host port mapping.

### Backend keeps restarting

```powershell
podman compose logs backend
podman compose logs postgres
podman compose exec postgres pg_isready -U serviqora -d serviqora
```

Typical causes:

- database is not healthy
- invalid `SECRET_KEY`
- Alembic migration error
- incorrect database URL

### Frontend shows 502

```powershell
podman compose exec frontend wget -qO- http://backend:8000/health
podman compose logs frontend
podman compose logs backend
```

### npm ci fails

- Confirm Node 22.
- Delete only local `node_modules`, not `package-lock.json`.
- Re-run `npm ci`.
- Check corporate proxy and npm registry policy.

### PowerShell activation blocked

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
```

## 26. Rollback and cleanup

Stop containers without deleting data:

```powershell
podman compose down
```

Delete local PostgreSQL data only when intentional:

```powershell
podman compose down -v
```

Discard uncommitted changes:

```powershell
git status
git restore .
git clean -nd
git clean -fd
```

Review `git clean -nd` before `git clean -fd`.

## 27. Definition of done

- [ ] Tools return expected versions.
- [ ] Repository is private and protected.
- [ ] Copilot instructions are recognized.
- [ ] Compose configuration validates.
- [ ] PostgreSQL, backend, and frontend start.
- [ ] Browser acceptance flow works.
- [ ] Backend tests, Ruff, and mypy pass.
- [ ] Frontend lint and build pass.
- [ ] Bicep builds.
- [ ] Mermaid renders.
- [ ] CI is green.
- [ ] No secret or generated artifact is tracked.
- [ ] Phase 0 pull request is merged.

## 28. Official references

- GitHub Copilot instructions: https://docs.github.com/copilot/how-tos/configure-custom-instructions/add-repository-instructions
- Podman Desktop: https://podman-desktop.io/docs
- Azure Bicep: https://learn.microsoft.com/azure/azure-resource-manager/bicep/
