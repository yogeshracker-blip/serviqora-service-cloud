# Infrastructure

Serviqora Service Cloud is Azure-first for production deployment.

## Supported tracks

- Local application development: `docker-compose.yml`
- Local Kubernetes learning: `k8s/` and `scripts/kubernetes/`
- Primary Azure deployment: `infrastructure/azure/`
- Optional future AKS work: `infrastructure/aks/README.md`

## Read in this order

1. `docs/development-plan/01-PHASE-0-LOCAL-BASELINE.md`
2. `docs/development-plan/03-PHASE-1.5-LOCAL-KUBERNETES.md`
3. `docs/development-plan/04-PHASE-2-REQUEST-PRODUCTION.md`
4. `docs/AZURE-DEPLOYMENT-GUIDE.md`
5. `docs/development-plan/10-PHASE-8-PLATFORM-AKS.md`

Azure Container Apps is the initial production target. The presence of Kubernetes manifests does not approve a production AKS migration.
