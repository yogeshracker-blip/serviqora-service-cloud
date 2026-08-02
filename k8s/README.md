# Optional Kubernetes and AKS reference

## 1. Position

These manifests are **not the primary Serviqora production deployment path**. The supported baseline is Azure Container Apps under `infrastructure/azure/`.

Kubernetes/AKS is classified as **Phase 8 optional evolution**, not the phase after developer setup or Phase 1.

## 2. Plain-language explanation

Azure Container Apps lets Serviqora run containers without operating a Kubernetes cluster. AKS gives more control, but the team becomes responsible for more platform engineering: node pools, cluster upgrades, ingress, policy, workload identity, secrets, network rules, autoscaling, observability, backup, cost, and incident response.

Therefore, AKS is valuable only when that extra control solves a real requirement.

## 3. Decision criteria

Approve an AKS investigation only when one or more of these are demonstrated:

- A required Kubernetes operator or custom resource definition.
- Specialized GPU, node-pool, storage, or scheduling needs.
- Service-mesh or pod-level networking controls not achievable acceptably on Container Apps.
- A Kubernetes-native enterprise product that cannot be used appropriately elsewhere.
- Multi-cluster or advanced platform-engineering requirements.
- Measured cost, performance, or reliability advantage.
- A team with clear AKS ownership and operational capacity.

Do not use these as reasons:

- “Kubernetes is popular.”
- “The repository already has YAML.”
- “Microservices always require Kubernetes.”
- “It will look better in an architecture interview.”

## 4. Readiness checklist before an AKS proof of concept

- Phase 2 operational maturity is complete.
- Application metrics and scaling behavior are measured.
- Container Apps limitations are documented with evidence.
- Cost and staffing comparison exists.
- Security and platform owners approve the trial.
- Landing-zone, network, identity, policy, GitOps, observability, backup, upgrade, and DR designs exist.
- A low-risk stateless candidate workload is selected.
- Rollback to Container Apps is defined.

## 5. Suggested Phase 8 migration sequence

1. Write an ADR describing the problem and alternatives.
2. Create a non-production AKS landing zone.
3. Configure workload identity and ACR integration.
4. Configure ingress/TLS, Key Vault CSI or approved secret mechanism, network policy, Azure Policy, logs, metrics, traces, and GitOps.
5. Use managed Azure Database for PostgreSQL; do not deploy production PostgreSQL inside the cluster.
6. Migrate one low-risk stateless worker or API component.
7. Run load, failure, upgrade, security, recovery, and cost tests.
8. Compare results with Container Apps.
9. Continue only if the decision remains justified.

## 6. Before using the retained manifests

1. Replace image references and example hostnames.
2. Never commit real Kubernetes secrets.
3. Use Azure Key Vault CSI Driver or another approved secret controller.
4. Use Azure Database for PostgreSQL Flexible Server in production; any in-cluster PostgreSQL manifest is development-only.
5. Add AKS workload identity, ACR integration, ingress/TLS, observability, backup, policy, autoscaling, disruption budgets, and resource controls.
6. Extend egress policies for DNS, PostgreSQL, email, object storage, messaging, AI services, and observability endpoints as needed.
7. Validate customer/agent traffic and internal-note privacy after migration.

## 7. What can stay outside AKS

Even if Phase 8 is approved, Serviqora can continue using managed Azure services:

- Azure Database for PostgreSQL.
- Azure Key Vault.
- Azure Container Registry.
- Blob Storage.
- Service Bus/Event Grid.
- Application Insights and Log Analytics.
- Front Door/WAF.

AKS adoption does not require moving every component or converting to a fully self-managed platform.

## Status language used in these documents

- **Implemented**: code or infrastructure is present in the supplied project baseline.
- **Partially implemented**: a foundation exists, but production behavior, validation, or supporting capabilities are incomplete.
- **Planned**: intentionally sequenced future work; it must not be presented as available functionality.
- **Optional**: considered only after a formal architecture decision and measurable need.
- **Recommended**: proposed programme guidance added in revision 3.0; it is not evidence that the feature already exists.
