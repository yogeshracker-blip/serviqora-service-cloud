# Phase 8 - Production platform engineering and optional AKS evolution

## 1. Objective

First harden the existing Azure Container Apps platform. Then make an evidence-based decision on whether Serviqora requires production AKS. If approved, implement a secure, private, GitOps-managed AKS platform using workload identity, Key Vault integration, policy, autoscaling, observability, and tested recovery.

Phase 1.5 already provides Kubernetes learning. Phase 8 is not required merely for resume value.

## 2. Prerequisite gate

- Enterprise controls and production readiness from Phase 7 are complete.
- SLOs, load tests, security pipeline, backup/restore, and DR exercises exist.
- Platform engineering ownership and on-call capacity exist.
- Container Apps limitations are measured and documented.

## 3. Implementation order

```text
8A Harden Azure Container Apps
8B Write and approve AKS adoption ADR
8C Build AKS landing zone and cluster
8D Package/deploy Serviqora with Helm and GitOps
8E Security, networking, secrets, autoscaling, and observability
8F Migration, validation, rollback, and DR
8G AWS mapping for architecture learning
```

# Part A - Harden Azure Container Apps first

## 4. Container Apps gap assessment

Measure and document:

- revision/deployment control
- traffic splitting and rollback
- min/max replicas and scaling latency
- background worker scaling
- private networking and egress
- managed identity/Key Vault access
- WAF/edge routing
- observability and logs
- GPU/special hardware need
- custom daemon/operator/service-mesh need
- cost and operational effort

Create `docs/adr/0010-aks-adoption-decision.md` only after this assessment.

## 5. Revisions and release strategy

Use multiple revisions for controlled deployments when required.

### Azure portal GUI

1. Open frontend/backend Container App.
2. Select **Revisions and replicas**.
3. Review revision mode.
4. For a test deployment, create a new revision with a new immutable image digest/tag.
5. Verify new revision health before traffic.
6. Split a small percentage of traffic when multiple revision mode and policy allow.
7. Observe Application Insights and business metrics.
8. Move traffic or roll back.

### Deployment workflow

Update `.github/workflows/deploy-azure.yml` to:

- build immutable images
- scan/sign/attest
- deploy dev/test automatically after approval policy
- deploy stage/prod through protected environments
- run migration precheck/job
- verify health
- run smoke tests
- shift traffic
- automatically stop on error thresholds

Never rely on `latest` in higher environments.

## 6. Managed identity and secret hardening

1. Use user-assigned managed identity for ACR pull, Key Vault secret read, Blob, Foundry, and Search according to least privilege.
2. Remove static account keys/client secrets where identity is supported.
3. Rotate remaining secrets.
4. Use separate identities per environment; consider workload separation for API/worker if permissions differ materially.
5. Audit Key Vault access and deny public network access where the architecture supports private connectivity.

Azure portal:

- Container App > Identity
- target resource > Access Control (IAM)
- Key Vault > Networking and IAM
- Storage > Networking and IAM

## 7. Private networking and egress

Harden:

- Container Apps environment VNet integration
- internal backend ingress
- PostgreSQL private access/private DNS
- private endpoints where appropriate
- controlled outbound egress through approved architecture
- DNS resolution and monitoring

Test from Container App console/logs without exposing secrets.

## 8. Edge/WAF and custom domain

Select Azure Front Door or Application Gateway based on architecture, region, private origin, WAF, latency, and cost requirements. Record ADR.

GUI sequence after resource creation:

1. Add Serviqora frontend origin.
2. Configure health probe.
3. Configure route and HTTPS.
4. Add custom domain.
5. Validate DNS ownership.
6. Enable managed certificate or approved certificate path.
7. Associate WAF policy.
8. Start WAF in detection mode for tuning where policy permits.
9. Review false positives.
10. Move to prevention mode after testing.

Backend remains non-public unless a documented integration endpoint requires controlled exposure.

## 9. Scaling and cost

Configure separate rules:

- frontend HTTP concurrency
- backend HTTP concurrency
- worker queue/outbox age or event source
- minimum replicas for latency/SLO
- maximum replicas based on PostgreSQL connection capacity

Run load tests and verify:

- scale-out time
- connection pool limits
- queue drain
- error rate
- cost

## 10. Container Apps completion gate

If Container Apps meets functional, security, performance, reliability, and cost requirements, remain on Container Apps. AKS is not automatically better.

# Part B - AKS adoption decision

## 11. Create the ADR

`docs/adr/0010-aks-adoption-decision.md` must answer:

- What specific requirement cannot be met acceptably on Container Apps?
- Is a custom Kubernetes operator required?
- Is a service mesh required?
- Are GPU/special node pools required?
- Are advanced pod-level network/security controls required?
- Are there many independently owned deployable services?
- Is multi-cluster/multi-region Kubernetes required?
- Does the team have 24x7 cluster/platform ownership?
- What is the added monthly cost?
- What new failure modes and patch responsibilities are introduced?
- What is the migration and rollback plan?

Decision options:

```text
Stay on Container Apps
Hybrid: selected workloads on AKS
Migrate application platform to AKS
Reassess later at measurable threshold
```

Approval should include architecture, security, operations, finance, and product ownership.

# Part C - AKS implementation after approval

## 12. Repository structure

Only after approval create:

```text
infrastructure/aks/
├── main.bicep
├── modules/
│   ├── network.bicep
│   ├── aks.bicep
│   ├── acr.bicep
│   ├── key-vault.bicep
│   ├── monitoring.bicep
│   ├── ingress.bicep
│   └── identities.bicep
├── parameters/
│   ├── dev.bicepparam
│   ├── stage.bicepparam
│   └── prod.bicepparam
└── scripts/
    ├── deploy.ps1
    ├── bootstrap-gitops.ps1
    └── validate.ps1

deploy/helm/serviqora/
k8s/overlays/aks/
gitops/clusters/<environment>/
```

## 13. AKS architecture baseline

Recommended:

```text
Azure Front Door/Application Gateway + WAF
 -> private AKS ingress
 -> frontend/API/worker workloads
 -> private PostgreSQL Flexible Server
 -> Blob/Key Vault/Foundry/Search through managed identity/private networking

ACR -> signed images
GitHub OIDC -> Bicep platform deployment
GitOps controller -> Kubernetes application deployment
Azure Monitor + OTel/Prometheus/Grafana -> telemetry
```

## 14. Network plan

Before deployment define non-overlapping CIDRs for:

- hub/spoke VNet if enterprise landing zone uses it
- AKS node subnet
- pod IP strategy according to chosen Azure CNI mode
- ingress/Application Gateway subnet where required
- private endpoint subnet
- PostgreSQL delegated subnet if using VNet integration
- service CIDR
- DNS service IP

Validate against corporate networks, VPN/ExpressRoute, other environments, and future growth.

Create `docs/aks/NETWORK-PLAN.md` with CIDR table and IP-capacity calculation.

## 15. Azure portal access and permissions

Required roles depend on enterprise policy. Verify ability to:

- create resource group/VNet/AKS/identities
- assign roles
- create private DNS links
- access ACR/Key Vault
- configure monitoring

Use least privilege and privileged identity management where available. Do not use Owner permanently for convenience.

## 16. Deploy AKS using Bicep, not portal-only

Portal is used for learning/verification, but reproducible deployment uses Bicep.

### PowerShell preflight

```powershell
az login
az account set --subscription "<subscription>"
az account show -o table
az extension add --name aks-preview --upgrade
az provider register --namespace Microsoft.ContainerService
az provider register --namespace Microsoft.Network
az provider register --namespace Microsoft.ManagedIdentity
az provider register --namespace Microsoft.PolicyInsights
```

Use preview extension/features only when the approved design requires them; otherwise remove the preview dependency.

### Bicep validation

```powershell
az bicep build --file infrastructure/aks/main.bicep
az deployment sub what-if --location centralindia --template-file infrastructure/aks/main.bicep --parameters infrastructure/aks/parameters/dev.bicepparam
```

Use subscription or resource-group scope according to template design.

## 17. Cluster configuration

Recommended capabilities:

- private cluster
- managed Microsoft Entra integration
- Azure RBAC for Kubernetes authorization when approved
- OIDC issuer
- Microsoft Entra Workload ID
- Azure Key Vault Secrets Store CSI add-on or approved external secrets approach
- ACR integration
- Azure Policy add-on
- managed monitoring
- separate system and user node pools
- availability zones where supported/required
- autoscaling
- automatic upgrade/maintenance strategy

Pin Kubernetes version policy and document upgrade cadence. Do not select a version solely from memory; query versions available in the target region at deployment time:

```powershell
az aks get-versions --location centralindia -o table
```

## 18. Portal verification after Bicep deployment

1. Azure portal > **Kubernetes services**.
2. Open the cluster.
3. Verify cluster is private and healthy.
4. Review **Node pools**: system/user mode, zones, autoscaling, sizes.
5. Review **Networking**: plugin/mode, private DNS, API access.
6. Review **Security configuration**: workload identity/OIDC, Defender/Policy as approved.
7. Review **Integrations**: ACR, monitoring, Key Vault provider.
8. Open resource group and node resource group.
9. Confirm no unexpected public IP/resource.
10. Review Activity Log and deployment history.

## 19. Get credentials safely

For an authorized admin/developer:

```powershell
az aks get-credentials --resource-group <rg> --name <cluster> --overwrite-existing
kubectl config current-context
kubectl cluster-info
kubectl get nodes -o wide
```

Use Azure/Entra authorization, not shared admin kubeconfig. Disable local accounts where approved and tested.

## 20. Namespaces, RBAC, quotas, and policies

Create namespaces per environment/workload boundary, not per microfeature.

```text
serviqora
serviqora-observability
serviqora-gitops
```

Add:

- ServiceAccounts
- Role/RoleBinding for application operators
- ResourceQuota
- LimitRange
- Pod Security Admission labels/standards
- NetworkPolicy

Do not grant application pods Kubernetes API permissions unless needed.

## 21. Workload Identity

### Azure setup

1. Create a user-assigned managed identity per workload/permission boundary.
2. Grant it data-plane roles on Key Vault/Blob/Foundry/Search as required.
3. Create Kubernetes ServiceAccount with client ID annotation according to current AKS Workload Identity guidance.
4. Create federated identity credential linking issuer, namespace, and service account.
5. Label pods for workload identity use where required.
6. Use `DefaultAzureCredential` in Python.

### Verify

Deploy a minimal diagnostic pod/service account in dev and request a safe resource operation, such as listing a known Blob container where authorized. Do not output secrets.

## 22. Key Vault CSI or external secrets

Choose one approved pattern:

- Key Vault Secrets Store CSI mounted files and optional sync
- External Secrets operator with Key Vault provider
- application retrieves secret through managed identity

Avoid environment-variable secret sprawl. For the database URL, consider application retrieval or controlled secret injection with rotation procedure.

GUI verification:

1. Key Vault > IAM: workload identity role.
2. AKS > add-on/integration state.
3. Kubernetes SecretProviderClass/ExternalSecret status.
4. Pod mount/reference works.
5. Rotation test updates workload safely.

## 23. ACR and image policy

- use private ACR
- attach/grant AcrPull to kubelet/workload identity as designed
- deploy by digest
- verify signature/attestation through admission policy/tooling
- restrict unapproved registries

Test an unsigned/unapproved image in dev and confirm policy behavior.

## 24. Helm chart hardening

`deploy/helm/serviqora` should support:

- frontend, backend, worker, migration Job
- image repository/digest
- replicas/resources
- probes
- ServiceAccounts
- environment-specific ConfigMaps
- external Secret references
- Services/Ingress
- HPA/KEDA
- PDB
- NetworkPolicy
- topology spread/anti-affinity
- security context
- ServiceMonitor/telemetry annotations

Commands:

```powershell
helm dependency update deploy\helm\serviqora
helm lint deploy\helm\serviqora
helm template serviqora deploy\helm\serviqora -f deploy\helm\serviqora\values-dev.yaml > reports\serviqora-dev-rendered.yaml
```

Validate rendered YAML with approved schema/policy tools.

## 25. Migration Job

Deploy database migration as a pre-deployment Job or controlled GitOps hook.

Requirements:

- one execution per release
- no concurrent migration
- timeout and logs
- backup/restore gate for risky migration
- application compatibility strategy
- successful completion before traffic to incompatible code

Never run Alembic from every API pod in production.

## 26. GitOps with Argo CD

Use a dedicated GitOps repository or clearly separated directory and access policy.

Bootstrap flow:

1. install Argo CD from pinned reviewed manifests/chart
2. expose UI through secure admin access/port-forward, not public default
3. integrate SSO/RBAC
4. register Git repository using approved credential/identity
5. create AppProject with allowed repos/destinations/resources
6. create environment Application
7. enable automated sync only after manual flow is proven
8. configure sync waves/hooks for migration and app
9. configure drift detection and notifications

PowerShell examples after installation:

```powershell
kubectl get pods -n argocd
kubectl port-forward service/argocd-server -n argocd 8443:443
```

GUI:

1. Open `https://localhost:8443`.
2. Sign in through configured SSO/admin bootstrap.
3. Open Serviqora application.
4. Review desired/live diff.
5. Sync dev.
6. Inspect resource tree and health.
7. Introduce a safe drift in dev, observe OutOfSync, then reconcile.

## 27. Ingress and WAF

Choose and document:

- Application Gateway for Containers/Application Gateway ingress approach
- NGINX or another controller behind Front Door/WAF
- internal ingress plus edge proxy

Requirements:

- private origin where possible
- TLS/certificate automation
- health probes
- body limits for attachments
- WebSocket needs if introduced
- rate limits
- WAF
- source IP/forwarded header trust

Do not trust arbitrary `X-Forwarded-*`; configure trusted proxy chain.

## 28. NetworkPolicy

Start with observed flows, then default deny.

Required flows may include:

- DNS
- ingress controller -> frontend
- frontend -> backend
- backend/worker/migration -> PostgreSQL
- backend/worker -> Blob/Key Vault/Foundry/Search/email/webhooks
- telemetry -> collector/exporter
- GitOps/monitoring system flows

Use FQDN-aware egress only through a compatible approved solution; standard NetworkPolicy is IP/label based.

Test policies in dev using connectivity pods and application E2E.

## 29. Pod security and runtime

Enforce:

- runAsNonRoot
- readOnlyRootFilesystem where app supports it
- drop all capabilities
- no privilege escalation
- seccomp RuntimeDefault
- no hostPath/hostNetwork/hostPID unless approved
- writable emptyDir only where required
- minimal ServiceAccount token mounting
- resource requests/limits

Use policy-as-code/admission controls to block violations.

## 30. HPA, KEDA, and Cluster Autoscaler

### HPA

- API/frontend by CPU/memory/custom request metrics
- resource requests mandatory

### KEDA

- worker by Service Bus/event source/outbox metric only after robust metric/trigger design

### Cluster Autoscaler

- enable on user node pools
- define min/max and scale-down safety
- test pending pods cause scale-out

Validation:

```powershell
kubectl top nodes
kubectl top pods -n serviqora
kubectl get hpa -n serviqora
kubectl get scaledobject -n serviqora
kubectl get nodes -w
```

Confirm scale does not exceed database/third-party capacity.

## 31. Availability controls

Add:

- multiple replicas for critical stateless workloads
- topology spread across zones/nodes
- pod anti-affinity where justified
- PDB
- graceful termination
- readiness gate before traffic
- rolling update settings
- surge/unavailable limits

Test node drain in non-production:

```powershell
kubectl drain <node> --ignore-daemonsets --delete-emptydir-data
kubectl get pods -n serviqora -w
kubectl uncordon <node>
```

Review PDB behavior before using `--force` or deleting unmanaged pods.

## 32. Observability

Use:

- Azure Monitor managed experience according to approved design
- OpenTelemetry instrumentation
- managed Prometheus/Grafana or approved stack
- Container Insights/log collection
- Kubernetes events and control-plane logs

Dashboards:

- cluster/node health
- pod restarts/OOM/throttling
- API/worker SLOs
- ingress latency/errors
- HPA/KEDA/autoscaler
- PostgreSQL dependencies
- GitOps sync status

Alert on user impact, not every transient Kubernetes event.

## 33. Backup and recovery

Application state remains in managed services where possible:

- PostgreSQL PITR/geo strategy
- Blob redundancy/retention
- Git for desired state
- Key Vault recovery
- search/index rebuild

Back up cluster-resident state only when necessary, such as GitOps/controller configuration not fully declarative. Use an approved AKS backup solution and test restore.

## 34. AKS upgrade procedure

1. review supported versions and release notes
2. test in dev
3. validate add-on/controller compatibility
4. upgrade control plane/node pools according to Azure process
5. monitor workload/PDB
6. run smoke/E2E/load checks
7. promote to stage/prod through change management
8. retain rollback/recovery plan; Kubernetes downgrade may not be supported, so use node pool/redeploy strategies

Automate version drift reporting.

## 35. Migration from Container Apps to AKS

Use parallel deployment.

1. deploy AKS platform and Serviqora with no production traffic
2. connect to a non-production database first
3. pass E2E, security, load, and failure tests
4. establish production database/network path without dual writers
5. deploy same application version to Container Apps and AKS
6. route small canary traffic where architecture supports safe stateless testing
7. monitor SLO/business metrics
8. increase traffic in controlled steps
9. retain Container Apps rollback window
10. remove old platform only after stability and cost review

Do not run two independent writers with incompatible schema or background jobs. Ensure only one active worker/automation set when required.

## 36. Rollback from AKS

Preconditions:

- Container Apps known-good revision retained or reproducibly deployable
- database schema backward compatibility or rollback plan
- edge traffic switch documented
- worker single-active control

Rollback steps:

1. stop/scale AKS worker and high-impact jobs
2. route traffic back to Container Apps
3. verify health, sessions, integrations, and outbox
4. preserve AKS logs/evidence
5. resolve migration issue before retry

## 37. Azure portal AKS operational GUI

Use portal for observation and controlled operations:

- Workloads/Services/Ingress when available
- node pools
- insights/monitoring
- networking
- policies/recommendations
- activity log
- Defender for Cloud recommendations
- resource health
- cost analysis

Do not make manual portal changes that GitOps/Bicep will immediately revert without documenting the emergency procedure.

# Part D - AWS mapping for learning

## 38. Service mapping

| Azure | AWS equivalent |
|---|---|
| Azure Container Apps | ECS Fargate or App Runner |
| AKS | EKS |
| Azure Container Registry | ECR |
| Azure Database for PostgreSQL Flexible Server | RDS/Aurora PostgreSQL |
| Azure Blob Storage | S3 |
| Azure Key Vault | Secrets Manager/KMS |
| Application Insights/Azure Monitor | CloudWatch/X-Ray/Managed Prometheus |
| Azure Front Door | CloudFront/Global Accelerator |
| Application Gateway/WAF | ALB/NLB and AWS WAF |
| Microsoft Entra Workload ID | EKS IAM Roles for Service Accounts/Pod Identity |
| Azure Policy for AKS | admission policy ecosystem/AWS policy controls |
| Argo CD | Argo CD on EKS |

Create architecture mapping and cost/operational comparison. Deployment to AWS is optional and requires a separate approved infrastructure track.

## 39. Complete validation commands

```powershell
az bicep build --file infrastructure/aks/main.bicep
helm lint deploy\helm\serviqora
kubectl diff -k k8s\overlays\aks
kubectl get nodes -o wide
kubectl get all -n serviqora
kubectl get networkpolicy -n serviqora
kubectl get hpa -n serviqora
kubectl auth can-i --list --as=system:serviceaccount:serviqora:serviqora-backend -n serviqora
```

Run:

- E2E
- load
- security policy
- failover
- node drain
- autoscaling
- rollback
- backup/restore
- GitOps drift

## 40. Common failures

### Pods cannot access Key Vault

- verify OIDC/workload identity enabled
- ServiceAccount annotation/client ID
- pod label required by current implementation
- federated credential subject/issuer/audience
- Key Vault data-plane role
- network/DNS

### Pods cannot pull from ACR

- verify kubelet identity/AcrPull or approved identity path
- image digest/repository
- ACR network restrictions/private DNS
- signature policy

### HPA scales pods but nodes are full

- Cluster Autoscaler/node pool limits
- resource requests too large
- quota/VM SKU capacity
- affinity/topology constraints

### GitOps shows endless OutOfSync

- server-generated/defaulted fields
- mutating webhooks
- Helm nondeterminism
- manual changes
- ignore-difference policy must be narrow and documented

### Private cluster inaccessible

Use approved network path, VPN/jump host/Cloud Shell integration according to enterprise design. Do not enable public API temporarily without security approval.

## 41. Definition of done

### Container Apps hardening

- [ ] immutable signed images and protected deployment workflow
- [ ] revision/traffic/rollback tested
- [ ] managed identity and private networking hardened
- [ ] WAF/custom domain configured
- [ ] scaling, SLO, and cost validated

### AKS decision

- [ ] ADR contains measured requirement, cost, ownership, risks, and rollback
- [ ] architecture/security/operations/finance approve

### AKS implementation when approved

- [ ] private AKS landing zone deployed through Bicep
- [ ] Entra/RBAC/workload identity/Key Vault integration works
- [ ] ACR signed image policy works
- [ ] Helm and GitOps are reproducible
- [ ] ingress/WAF/TLS works
- [ ] NetworkPolicy and pod security enforced
- [ ] HPA/KEDA/Cluster Autoscaler tested
- [ ] PDB/topology/graceful rollout tested
- [ ] observability and alerts work
- [ ] backup/restore/upgrade/DR tested
- [ ] parallel migration and rollback proven
- [ ] platform runbooks and ownership exist

## 42. Official references

- AKS Workload Identity: https://learn.microsoft.com/azure/aks/workload-identity-overview
- Deploy AKS Workload Identity: https://learn.microsoft.com/azure/aks/workload-identity-deploy-cluster
- Key Vault CSI identity access: https://learn.microsoft.com/azure/aks/csi-secrets-store-identity-access
- Kubernetes Kustomize: https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/

## 37. Copilot/Claude execution prompt

```text
Do not create or deploy AKS until docs/adr/0010-aks-adoption-decision.md is approved. First evaluate whether Azure Container Apps can satisfy the requirement. When AKS is approved, implement one platform slice at a time: landing zone/network, private cluster, ACR and Workload Identity, Key Vault CSI, Helm, GitOps, ingress/WAF, policy/security, autoscaling, observability, or backup/DR. Begin with Bicep what-if and an IP/cost/capacity plan. Do not use static cloud credentials or embed secrets in Helm values. Validate in dev, document portal and CLI evidence, exercise rollback/failure, and report ongoing operational ownership and cost.
```

