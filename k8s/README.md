# Serviqora Kubernetes learning and future AKS structure

Kubernetes has two separate purposes in this repository:

1. **Phase 1.5 local learning:** Podman Desktop + Kind, Kustomize, kubectl, probes, persistence, scaling, rollout, rollback, Ingress, NetworkPolicy, HPA, and Helm.
2. **Phase 8 optional production AKS:** created only after the AKS adoption ADR is approved. Azure Container Apps remains the primary production platform today.

## Directory map

```text
k8s/
├── base/                    # Portable frontend/backend/migration resources
├── components/dev-postgres # Development-only PostgreSQL StatefulSet
├── overlays/local-kind/    # Local Podman Desktop + Kind configuration
├── overlays/aks/           # Phase 8 guidance; not deployable yet
├── addons/                 # Apply only after the baseline works
└── legacy-flat/            # Original flat manifests retained for comparison
```

## Automated local sequence

Open PowerShell at the repository root:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\kubernetes\create-kind-cluster.ps1
.\scripts\kubernetes\build-load-images.ps1
.\scripts\kubernetes\deploy-local.ps1
.\scripts\kubernetes\validate-local.ps1
```

In separate PowerShell windows:

```powershell
kubectl port-forward service/frontend 8080:80 -n serviqora
kubectl port-forward service/backend 8000:8000 -n serviqora
```

Open `http://localhost:8080` and `http://localhost:8000/docs`.

Read the full lab in `docs/development-plan/03-PHASE-1.5-LOCAL-KUBERNETES.md` before applying add-ons.
