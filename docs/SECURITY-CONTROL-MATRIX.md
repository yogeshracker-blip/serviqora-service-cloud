# Security control matrix

| Control area | Required implementation | Primary evidence |
|---|---|---|
| Tenant isolation | organization-scoped schema/queries/storage/events/search/AI | cross-tenant tests and code review |
| Authentication | short access tokens, rotating revocable refresh sessions, SSO later | auth tests, session records, audit events |
| Authorization | centralized object/action policies | authorization matrix and negative tests |
| Secrets | environment/Key Vault references; no tracked credentials | secret scan and deployment configuration |
| Data protection | TLS, encryption at rest, sensitive-field controls | cloud configuration and threat model |
| Audit | immutable-enough security/administrative events with actor, tenant, target, time | audit queries and retention policy |
| Input/output safety | validation, encoding, safe errors, upload controls | API tests, DAST, upload tests |
| Supply chain | locked dependencies, SBOM, scanning, signed images/provenance | CI artifacts and registry policy |
| Infrastructure | private networking, managed identity, least privilege, policy | Bicep review, what-if, Azure Policy |
| Availability | probes, autoscaling, backups, restore tests, DR | dashboards, restore and failover evidence |
| Privacy | minimization, retention, export, deletion, access logging | privacy workflow tests and policy |
| AI safety | tenant-safe retrieval, citations, evaluations, human approval, kill switch | evaluation reports and audit trail |

## Per-feature security review

1. Identify assets and trust boundaries.
2. Define tenant ownership and roles.
3. Define sensitive data and retention.
4. Identify abuse cases and external inputs.
5. Add server-side controls and tests.
6. Verify logs, metrics, traces, errors, and audit payloads do not leak secrets.
7. Validate deployment identity and permissions.
8. Document residual risk and rollback.
