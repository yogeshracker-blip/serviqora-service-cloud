# Phase 1.5 - Local Kubernetes learning with Podman Desktop and Kind

## 1. Objective

Run the same Serviqora frontend, backend, migration, and PostgreSQL workloads as Kubernetes resources on a local Kind cluster backed by Podman. This is a required learning and portfolio phase, but it does not replace Azure Container Apps as the initial production platform.

## 2. What you will learn

- Container image build and cluster image loading
- Kubernetes context and namespace management
- Deployment, ReplicaSet, Pod, Service, Job, StatefulSet, PVC, ConfigMap, and Secret
- startup, readiness, and liveness probes
- persistent PostgreSQL storage
- database migration through a Job
- port forwarding
- logs, events, exec, and troubleshooting
- self-healing
- manual scaling
- rolling update and rollback
- Kustomize base and overlay
- optional Ingress, NetworkPolicy, HPA, PDB, and Helm

## 3. Repository assets

```text
k8s/
├── base/
│   ├── namespace.yaml
│   ├── configmap.yaml
│   ├── migration-job.yaml
│   ├── backend.yaml
│   ├── frontend.yaml
│   └── kustomization.yaml
├── components/dev-postgres/
│   ├── postgres.yaml
│   └── kustomization.yaml
├── overlays/local-kind/
│   ├── configmap-patch.yaml
│   ├── replica-patch.yaml
│   ├── secret.env.example
│   └── kustomization.yaml
├── overlays/aks/
├── addons/
└── legacy-flat/

scripts/kubernetes/
├── create-kind-cluster.ps1
├── build-load-images.ps1
├── deploy-local.ps1
├── validate-local.ps1
└── cleanup-local.ps1
```

## 4. Prerequisites

Phase 0 must be complete. Confirm:

```powershell
podman --version
podman info
kind version
kubectl version --client
```

The Compose application must already work. Kubernetes troubleshooting is much harder when the underlying images are unverified.

## 5. Configure Podman on Windows

Current Podman Desktop guidance for Kind on Windows requires a compatible Podman configuration and commonly rootful mode.

### PowerShell

```powershell
podman machine stop
podman machine set --rootful
podman machine start
podman info
```

Check rootful state in the `host.security.rootless` output where available.

### Podman Desktop GUI

1. Open Podman Desktop.
2. Select **Settings > Resources**.
3. Verify the Podman machine shows **Running**.
4. Select **Settings > CLI Tools**.
5. Confirm Kind and kubectl are installed.
6. Select the Kubernetes status/context menu and note that no Serviqora Kind cluster exists yet.

## 6. Inspect the Kustomize output before creating the cluster

The local overlay needs a generated `secret.env`. Create a temporary local file:

```powershell
Copy-Item k8s\overlays\local-kind\secret.env.example k8s\overlays\local-kind\secret.env
kubectl kustomize k8s\overlays\local-kind | Out-File reports\local-kind-rendered.yaml -Encoding utf8
Remove-Item k8s\overlays\local-kind\secret.env
```

Open `reports/local-kind-rendered.yaml` in VS Code and inspect:

- namespace is `serviqora`
- backend image is `serviqora-backend:local`
- frontend image is `serviqora-frontend:local`
- replicas are one for the local overlay
- development PostgreSQL exists
- a migration Job exists
- generated Secret values are represented as encoded data in the rendered output

Delete the rendered file when no longer needed; it is under ignored `reports/`.

## 7. Create the cluster automatically

From the repository root:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\kubernetes\create-kind-cluster.ps1
```

The script:

1. selects Podman as the experimental Kind provider
2. validates `podman`, `kind`, and `kubectl`
3. creates `serviqora-local` if absent
4. selects context `kind-serviqora-local`
5. waits for the node
6. displays node details

Verify:

```powershell
kubectl config current-context
kubectl cluster-info
kubectl get nodes -o wide
```

Expected context:

```text
kind-serviqora-local
```

## 8. Create the cluster through Podman Desktop GUI instead

Use this method when learning the GUI:

1. Open Podman Desktop.
2. Select **Settings > Resources**.
3. Find the **Kind** tile.
4. Select **Create new**.
5. Enter cluster name `serviqora-local`.
6. Keep the default single control-plane node for this lab.
7. Select **Create**.
8. Use **Show logs** if creation fails.
9. After completion select **Go back to resources**.
10. Open the Kubernetes context menu in the status bar/tray.
11. Select `kind-serviqora-local`.

Then verify in PowerShell with the commands in the previous section.

## 9. Build the images with Podman

```powershell
.\scripts\kubernetes\build-load-images.ps1
```

Manual equivalent:

```powershell
podman build -t serviqora-backend:local .\backend
podman build -t serviqora-frontend:local .\frontend
podman images | Select-String serviqora
```

Inspect in Podman Desktop:

1. Select **Images**.
2. Confirm `serviqora-backend` tag `local`.
3. Confirm `serviqora-frontend` tag `local`.
4. Open each image and inspect layers, created time, and size.

## 10. Load images into Kind

The supplied script runs:

```powershell
$env:KIND_EXPERIMENTAL_PROVIDER = "podman"
kind load docker-image serviqora-backend:local --name serviqora-local
kind load docker-image serviqora-frontend:local --name serviqora-local
```

When the CLI load method fails in your Podman Desktop version, use GUI:

1. Open **Images**.
2. Select the local Serviqora image.
3. Open the actions menu.
4. Select the action to push/load the image into a Kind cluster.
5. Select `serviqora-local`.
6. Repeat for the other image.

Verify images inside the Kind node:

```powershell
podman exec serviqora-local-control-plane crictl images | Select-String serviqora
```

The exact Kind node container name can be found with:

```powershell
podman ps --format "table {{.Names}}\t{{.Image}}"
```

## 11. Deploy the local overlay

Run:

```powershell
.\scripts\kubernetes\deploy-local.ps1
```

The script:

1. selects the Kind context
2. optionally deletes the namespace when `-ResetData` is supplied
3. creates a random local PostgreSQL password and application secret
4. writes a temporary ignored `secret.env`
5. applies the Kustomize overlay
6. waits for PostgreSQL
7. recreates and waits for the migration Job
8. waits for backend and frontend Deployments
9. deletes the temporary secret file
10. displays resources

To reset all application data first:

```powershell
.\scripts\kubernetes\deploy-local.ps1 -ResetData
```

## 12. Understand the created resources

```powershell
kubectl get all -n serviqora
kubectl get configmap -n serviqora
kubectl get secret -n serviqora
kubectl get pvc -n serviqora
```

Expected resource types:

```text
Namespace
ConfigMap
Secret
StatefulSet/postgres-dev
Pod/postgres-dev-0
Service/postgres-dev
Job/serviqora-db-migrate
Deployment/serviqora-backend
ReplicaSet
Pod/serviqora-backend-...
Service/backend
Deployment/serviqora-frontend
ReplicaSet
Pod/serviqora-frontend-...
Service/frontend
PersistentVolumeClaim/data-postgres-dev-0
```

Do not decode or display the Secret during screenshots or demonstrations.

## 13. Validate the migration Job

```powershell
kubectl get jobs -n serviqora
kubectl describe job serviqora-db-migrate -n serviqora
kubectl logs job/serviqora-db-migrate -n serviqora
```

Expected status:

```text
Complete
```

Confirm Alembic version in PostgreSQL:

```powershell
kubectl exec -n serviqora postgres-dev-0 -- psql -U serviqora -d serviqora -c "select * from alembic_version;"
```

## 14. Validate Pods and probes

```powershell
kubectl get pods -n serviqora -o wide
kubectl describe pod -n serviqora -l app.kubernetes.io/name=serviqora-backend
kubectl describe pod -n serviqora -l app.kubernetes.io/name=serviqora-frontend
```

In **Conditions**, verify `Ready=True`.

Review probe failures in Events if a pod is not ready.

## 15. Run the supplied validation script

```powershell
.\scripts\kubernetes\validate-local.ps1
```

The script checks namespace, ready pods, Services, PVC, Job, and migration success.

## 16. Access the application using port forwarding

Open two PowerShell terminals.

Terminal 1:

```powershell
kubectl port-forward service/frontend 8080:80 -n serviqora
```

Terminal 2:

```powershell
kubectl port-forward service/backend 8000:8000 -n serviqora
```

Open:

- `http://localhost:8080`
- `http://localhost:8000/docs`
- `http://localhost:8000/health`

Keep the terminals open. `Ctrl+C` stops port forwarding.

## 17. Validate through Podman Desktop Kubernetes GUI

1. Open Podman Desktop.
2. Confirm context `kind-serviqora-local`.
3. Open **Kubernetes**.
4. Inspect:
   - Pods
   - Deployments
   - Services
   - ConfigMaps
   - Secrets metadata only
   - Jobs
   - StatefulSets
   - PersistentVolumeClaims
5. Open the backend pod.
6. Review logs, events, container status, resource requests/limits, and probes.
7. Repeat for frontend and PostgreSQL.

## 18. Troubleshooting commands

### Watch changes

```powershell
kubectl get pods -n serviqora -w
```

### Sort events

```powershell
kubectl get events -n serviqora --sort-by=.metadata.creationTimestamp
```

### Logs

```powershell
kubectl logs deployment/serviqora-backend -n serviqora
kubectl logs deployment/serviqora-frontend -n serviqora
kubectl logs postgres-dev-0 -n serviqora
kubectl logs job/serviqora-db-migrate -n serviqora
```

Previous crashed container:

```powershell
kubectl logs <pod-name> -n serviqora --previous
```

### Shell

```powershell
kubectl exec -it deployment/serviqora-backend -n serviqora -- /bin/sh
kubectl exec -it postgres-dev-0 -n serviqora -- /bin/sh
```

### DNS and service connectivity

```powershell
kubectl run netcheck --rm -it --restart=Never -n serviqora --image=curlimages/curl -- sh
```

Inside:

```sh
nslookup backend
nslookup postgres-dev
curl -v http://backend:8000/health
```

Exit with `exit`.

## 19. Exercise 1 - Self-healing

List backend pods:

```powershell
kubectl get pods -n serviqora -l app.kubernetes.io/name=serviqora-backend
```

Delete one:

```powershell
kubectl delete pod <backend-pod-name> -n serviqora
kubectl get pods -n serviqora -w
```

Observe:

- old pod terminates
- ReplicaSet creates a replacement
- replacement passes probes

Record before/after pod names in your lab notes.

## 20. Exercise 2 - Manual scaling

```powershell
kubectl scale deployment serviqora-backend --replicas=3 -n serviqora
kubectl rollout status deployment/serviqora-backend -n serviqora
kubectl get pods -n serviqora -l app.kubernetes.io/name=serviqora-backend
```

Return to one:

```powershell
kubectl scale deployment serviqora-backend --replicas=1 -n serviqora
```

Explain the hierarchy:

```text
Deployment -> ReplicaSet -> Pods -> Container
```

## 21. Exercise 3 - Rolling update

Make a harmless visible backend version change on a lab branch, or rebuild with a new tag.

```powershell
podman build -t serviqora-backend:v2 .\backend
$env:KIND_EXPERIMENTAL_PROVIDER = "podman"
kind load docker-image serviqora-backend:v2 --name serviqora-local
kubectl set image deployment/serviqora-backend api=serviqora-backend:v2 -n serviqora
kubectl rollout status deployment/serviqora-backend -n serviqora
kubectl rollout history deployment/serviqora-backend -n serviqora
```

## 22. Exercise 4 - Rollback

```powershell
kubectl rollout undo deployment/serviqora-backend -n serviqora
kubectl rollout status deployment/serviqora-backend -n serviqora
kubectl rollout history deployment/serviqora-backend -n serviqora
```

Verify the image:

```powershell
kubectl get deployment serviqora-backend -n serviqora -o jsonpath='{.spec.template.spec.containers[0].image}'
```

## 23. Exercise 5 - ConfigMap change

Edit `k8s/overlays/local-kind/configmap-patch.yaml`, for example a safe token expiry value.

Apply:

```powershell
Copy-Item k8s\overlays\local-kind\secret.env.example k8s\overlays\local-kind\secret.env
kubectl apply -k k8s\overlays\local-kind
Remove-Item k8s\overlays\local-kind\secret.env
kubectl rollout restart deployment/serviqora-backend -n serviqora
kubectl rollout status deployment/serviqora-backend -n serviqora
```

For normal lab use, prefer the deploy script because it generates secure local values.

## 24. Exercise 6 - Persistence

1. Create a request in the web UI.
2. Delete the PostgreSQL pod:

```powershell
kubectl delete pod postgres-dev-0 -n serviqora
kubectl rollout status statefulset/postgres-dev -n serviqora
```

3. Refresh the UI.
4. Confirm data remains because the PVC is retained.

Inspect:

```powershell
kubectl get pvc -n serviqora
kubectl describe pvc data-postgres-dev-0 -n serviqora
```

Deleting the namespace deletes the PVC and data in this lab.

## 25. Add HPA only after baseline validation

HPA needs resource requests and a working resource metrics API.

First test:

```powershell
kubectl top nodes
kubectl top pods -n serviqora
```

If metrics are unavailable, install a Metrics Server setup compatible with your Kind version. Follow the current Metrics Server/Kind documentation rather than copying an old insecure manifest.

Apply HPA:

```powershell
kubectl apply -f k8s\addons\hpa.yaml
kubectl get hpa -n serviqora -w
```

Generate lab load only against your local backend. Observe current/target CPU and replica changes.

Remove:

```powershell
kubectl delete -f k8s\addons\hpa.yaml
```

## 26. Add Ingress only after port forwarding works

The supplied Ingress expects an NGINX ingress class and host `serviqora.local`.

1. Install a current Kind-compatible ingress controller.
2. Verify controller pods and `IngressClass`.
3. Apply:

```powershell
kubectl apply -f k8s\addons\ingress.yaml
kubectl get ingress -n serviqora
```

4. Add a local hosts entry only when the controller exposes a reachable address:

Open Notepad as Administrator and edit:

```text
C:\Windows\System32\drivers\etc\hosts
```

Add an entry based on your controller exposure, for example:

```text
127.0.0.1 serviqora.local
```

5. Open `http://serviqora.local`.

Do not add TLS until HTTP routing works.

## 27. Add NetworkPolicy last

Kind's default network plugin and local configuration must enforce NetworkPolicy for the exercise to be meaningful. Confirm support first.

Apply:

```powershell
kubectl apply -f k8s\addons\network-policy.yaml
```

Immediately validate:

```powershell
kubectl exec deployment/serviqora-frontend -n serviqora -- wget -qO- http://backend:8000/health
kubectl get pods -n serviqora
```

The default-deny example is intentionally incomplete for external email, storage, and telemetry. Do not reuse it unchanged in production.

Rollback quickly if communication fails:

```powershell
kubectl delete -f k8s\addons\network-policy.yaml
```

## 28. Apply PodDisruptionBudget

PDB is more meaningful with more than one replica.

```powershell
kubectl scale deployment serviqora-backend --replicas=2 -n serviqora
kubectl scale deployment serviqora-frontend --replicas=2 -n serviqora
kubectl apply -f k8s\addons\pdb.yaml
kubectl get pdb -n serviqora
```

A single-node Kind cluster cannot demonstrate full node-maintenance behavior, but you can inspect allowed disruptions.

## 29. Helm learning step

Perform this only after understanding raw manifests and Kustomize.

Create:

```text
deploy/helm/serviqora/
├── Chart.yaml
├── values.yaml
├── values-local.yaml
├── values-aks.yaml
└── templates/
```

Recommended commands:

```powershell
helm create deploy\helm\serviqora
helm lint deploy\helm\serviqora
helm template serviqora deploy\helm\serviqora -f deploy\helm\serviqora\values-local.yaml
helm upgrade --install serviqora deploy\helm\serviqora -n serviqora --create-namespace -f deploy\helm\serviqora\values-local.yaml
helm list -n serviqora
```

Do not simply copy every Kustomize field into templates. Define a small, typed values surface.

## 30. Common failures

### `ImagePullBackOff`

```powershell
kubectl describe pod <pod> -n serviqora
```

Confirm:

- image tag matches `local`
- image was loaded into the correct Kind cluster
- `imagePullPolicy` is `IfNotPresent`

### Migration Job fails

```powershell
kubectl logs job/serviqora-db-migrate -n serviqora
kubectl get pods -n serviqora
kubectl logs postgres-dev-0 -n serviqora
```

Typical causes:

- PostgreSQL not ready
- invalid generated secret
- migration defect
- old failed Job not recreated

Re-run the deployment script, which deletes/recreates the Job after PostgreSQL is ready.

### Frontend returns 502

```powershell
kubectl exec deployment/serviqora-frontend -n serviqora -- wget -qO- http://backend:8000/health
kubectl logs deployment/serviqora-frontend -n serviqora
kubectl logs deployment/serviqora-backend -n serviqora
```

### PVC remains Pending

```powershell
kubectl get storageclass
kubectl describe pvc data-postgres-dev-0 -n serviqora
```

Confirm Kind has a default storage class/provisioner in your setup.

### Context points to another cluster

```powershell
kubectl config get-contexts
kubectl config use-context kind-serviqora-local
```

## 31. Cleanup

Delete only the app namespace:

```powershell
.\scripts\kubernetes\cleanup-local.ps1
```

Delete namespace and cluster:

```powershell
.\scripts\kubernetes\cleanup-local.ps1 -DeleteCluster
```

Podman Desktop GUI:

1. **Settings > Resources**.
2. Find Kind cluster.
3. Select Delete.
4. Confirm.

## 32. Definition of done

- [ ] Kind cluster is created with Podman.
- [ ] Context is correct.
- [ ] Images are built and loaded.
- [ ] Kustomize overlay renders.
- [ ] PostgreSQL StatefulSet and PVC are healthy.
- [ ] Alembic Job completes.
- [ ] Backend and frontend pods are ready.
- [ ] UI and API work through port forwarding.
- [ ] Podman Desktop displays resources.
- [ ] Self-healing is demonstrated.
- [ ] Manual scaling is demonstrated.
- [ ] Rolling update and rollback are demonstrated.
- [ ] Persistence is demonstrated.
- [ ] HPA, Ingress, NetworkPolicy, PDB, and Helm are understood and applied only in the documented order.
- [ ] Lab notes include commands, screenshots, failures, and resolutions.

## 33. Official references

- Podman Desktop Kind: https://podman-desktop.io/docs/kind
- Create a Kind cluster in Podman Desktop: https://podman-desktop.io/docs/kind/creating-a-kind-cluster
- Kubernetes apply: https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/
- Kubernetes Kustomize: https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/
- Kubernetes resource metrics: https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/

## 34. Copilot/Claude execution prompt

```text
Work only on the local Kubernetes learning track described in this guide. Do not create production AKS resources and do not change the Azure Container Apps architecture. First inspect k8s/base, k8s/components/dev-postgres, k8s/overlays/local-kind, k8s/addons, scripts/kubernetes, Dockerfiles, health endpoints, and nginx configuration. Validate the Kustomize render before editing. Make the smallest changes needed for a reproducible Podman Desktop + Kind deployment. Preserve temporary secret generation and never commit secret.env. Run or report: image build/load, migration Job, Pods, Services, PVC, probes, port forwarding, self-healing, scaling, rollout, rollback, and cleanup. Report exact files, commands, output, limitations, and manual Podman Desktop checks.
```

