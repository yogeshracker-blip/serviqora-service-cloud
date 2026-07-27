# Optional Kubernetes and AKS reference

These manifests are **not the primary Serviqora production deployment path**. The supported baseline is Azure Container Apps under `infrastructure/azure/`.

Retain these manifests as portable reference material for a possible later Azure Kubernetes Service deployment when Serviqora requires direct Kubernetes API access, custom operators, service-mesh control, or other cluster-level capabilities.

Before using them:

1. Replace image references and the example hostname.
2. Create `serviqora-secrets` through Azure Key Vault CSI Driver or another secret-management controller; never commit real credentials.
3. Use Azure Database for PostgreSQL Flexible Server in production. `postgres-dev.yaml` is only for non-production clusters.
4. Add AKS workload identity, Azure Container Registry integration, ingress/TLS, observability, backup, and policy controls.
5. Extend egress policies for DNS, PostgreSQL, email, object storage, and observability endpoints.

The frontend proxies `/api` to the backend service. TLS termination is expected at the ingress.
