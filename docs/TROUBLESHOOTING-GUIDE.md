# Troubleshooting guide

Use the phase-specific troubleshooting section first. This guide supplies the common triage sequence.

## 1. Preserve evidence

```powershell
git status
git diff
podman compose ps
podman compose logs --tail 300 backend
kubectl get events -n serviqora --sort-by=.metadata.creationTimestamp
```

Do not delete containers, volumes, pods, or resource groups before capturing logs and configuration.

## 2. Local containers

```powershell
podman machine list
podman info
podman compose config
podman compose up --build -d
podman compose ps
podman compose logs --tail 300 postgres
podman compose logs --tail 300 backend
podman compose logs --tail 300 frontend
```

Common causes:

- Podman machine stopped or wrong connection.
- Host port already in use.
- invalid/missing `SECRET_KEY`.
- PostgreSQL not healthy before migration.
- stale volume incompatible with a changed schema.
- frontend built with an incorrect API base URL.

Use `podman compose down -v` only when intentionally deleting local database data.

## 3. Backend

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
alembic current
alembic heads
alembic upgrade head
pytest -x -vv
ruff check app tests
mypy app
```

For API failures, capture the correlation ID, response body, backend log, authenticated role, organization/project, and request object ID.

## 4. Frontend

```powershell
Set-Location frontend
Remove-Item node_modules -Recurse -Force -ErrorAction SilentlyContinue
npm ci
npm run lint
npm run build
npm run dev
```

Use browser Developer Tools:

- Console for runtime exceptions.
- Network for URL, method, status, request, response, and cookies.
- Application for storage/cookie attributes.
- Accessibility tree for labels and focus.

Never paste access or refresh tokens into support notes.

## 5. Kubernetes

```powershell
kubectl config current-context
kubectl cluster-info
kubectl get nodes
kubectl kustomize k8s/overlays/local-kind
kubectl get all,pvc,configmap,job -n serviqora
kubectl get events -n serviqora --sort-by=.metadata.creationTimestamp
kubectl describe pod <pod> -n serviqora
kubectl logs <pod> -n serviqora --all-containers --previous
```

Typical states:

- `ImagePullBackOff`: image not loaded into Kind or name/pull policy mismatch.
- `CrashLoopBackOff`: inspect current and previous logs; verify env and migrations.
- `Pending`: inspect PVC, resources, taints, and scheduling events.
- readiness failure: test `/health` inside the pod and verify dependencies.
- migration Job failure: inspect Job pod logs before restarting application replicas.

## 6. Azure

```powershell
az account show
az group show --name <resource-group>
az deployment group list --resource-group <resource-group> --output table
az containerapp list --resource-group <resource-group> --output table
az containerapp logs show --name <app> --resource-group <resource-group> --follow
```

In the portal inspect Resource group > Deployments, Container App > Revisions and replicas, Log stream, Environment variables, Secrets, Metrics, and Application Insights failures. Use Bicep `what-if` before a corrective deployment.

## 7. Escalation record

Record:

- environment and timestamp;
- commit SHA and deployment revision;
- exact reproduction steps;
- expected and actual result;
- sanitized logs and correlation IDs;
- tenant/role context;
- recent migrations/config/deployments;
- mitigation and rollback status.
