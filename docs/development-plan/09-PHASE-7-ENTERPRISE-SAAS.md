# Phase 7 - Enterprise SaaS, security, reliability, compliance, and commercial readiness

## 1. Objective

Prepare Serviqora for real enterprise tenants. Add enterprise identity and lifecycle provisioning, a SaaS control plane, feature entitlements and usage metering, secure software-supply-chain controls, tested resilience and disaster recovery, privacy operations, and audit/compliance evidence.

## 2. Prerequisite gate

- Phases 0-6 are complete for the features offered commercially.
- The product has reliable audit, observability, automation, and tenant boundaries.
- AI can be disabled independently.
- Azure dev/test/stage environments are separated.
- Security and legal stakeholders have approved the commercial data model and regions.

## 3. Implementation order

```text
7.1 Enterprise identity architecture and Microsoft Entra OIDC
7.2 SAML and domain/identity-provider configuration
7.3 SCIM 2.0 user and group provisioning
7.4 Tenant provisioning and SaaS control plane
7.5 Plans, entitlements, usage metering, trials, and billing
7.6 Security pipeline, SBOM, signing, and vulnerability management
7.7 SLOs, performance, backup, restore, and disaster recovery
7.8 Privacy, retention, audit export, and compliance evidence
7.9 Production readiness review and go-live controls
```

## 4. Branches

```powershell
git switch main
git pull
git switch -c feat/phase-7-enterprise-oidc
```

Subsequent branches:

```text
feat/phase-7-saml-scim
feat/phase-7-control-plane
feat/phase-7-entitlements-metering
security/phase-7-supply-chain
reliability/phase-7-dr
compliance/phase-7-privacy-audit
```

# Part A - Enterprise identity

## 5. Identity architecture

Support identity providers through a common configuration:

```text
Local identity (existing, optional per tenant)
Microsoft Entra OIDC
Generic OIDC
SAML 2.0
SCIM provisioning
```

Do not store external provider passwords. The application validates tokens/assertions and maps external identities to internal users/memberships.

## 6. Identity data model

```text
identity_provider_configurations
- id
- organization_id
- provider_type
- display_name
- issuer/entity_id
- client_id/audience
- discovery_url/metadata_url
- secret_reference nullable
- certificate_fingerprint nullable
- domain_rules JSON
- jit_enabled
- is_enforced
- status

external_identities
- id
- organization_id
- user_id
- provider_configuration_id
- external_subject
- external_tenant_id nullable
- email_at_link
- last_login_at
- unique(provider_configuration_id, external_subject)

domain_verifications
sso_sessions/security_events
```

## 7. Microsoft Entra OIDC application registration through GUI

Use the Microsoft Entra admin center.

1. Sign in with a role allowed to register applications.
2. Switch to the correct directory.
3. Open **Entra ID > App registrations**.
4. Select **New registration**.
5. Name: `Serviqora Service Cloud - <environment>`.
6. For an enterprise SaaS product, choose the approved multi-tenant account type only after security/legal review. For initial internal testing, use single tenant.
7. Do not add broad Microsoft Graph permissions unless a feature requires them.
8. Select **Register**.
9. Record Application (client) ID and Directory (tenant) ID as non-secret configuration.
10. Open **Authentication**.
11. Add a Web redirect URI for the environment callback, for example:

```text
https://dev.serviqora.example.com/api/v1/auth/oidc/entra/callback
```

12. Add logout/front-channel settings according to implementation.
13. Keep implicit token flows disabled for the server-side authorization-code flow.
14. Open **Token configuration** and add only approved optional claims.
15. Open **API permissions** and keep minimum delegated permissions, commonly identity scopes only.
16. For a confidential client, prefer federated/managed patterns where supported; otherwise store client secret/certificate only in Key Vault and rotate it.
17. Open **Enterprise applications** and configure user assignment/visibility for test.

## 8. OIDC backend implementation

Create:

```text
backend/app/identity/
├── models.py
├── schemas.py
├── routes.py
├── oidc.py
├── saml.py
├── linking.py
├── provisioning.py
└── policies.py
```

Endpoints:

```text
GET  /api/v1/auth/oidc/{provider_id}/start
GET  /api/v1/auth/oidc/{provider_id}/callback
POST /api/v1/auth/oidc/{provider_id}/logout
GET/POST/PATCH identity provider admin routes
POST domain verification routes
```

Authorization-code flow:

1. user chooses tenant SSO or enters verified email/domain
2. server resolves identity configuration
3. create state, nonce, and PKCE values where appropriate
4. store short-lived transaction server-side
5. redirect to provider
6. validate state, nonce, issuer, audience, signature, timestamps, and code exchange
7. map/link external identity by immutable subject, not email alone
8. enforce tenant/domain/user assignment policy
9. create normal Serviqora session
10. audit login and provider details without tokens

## 9. Just-in-time provisioning

JIT may:

- create a user after validated SSO
- create membership only when tenant policy allows
- assign a restricted default role
- require admin approval for privileged roles

Never map role directly from untrusted claim without configured allow-list/mapping.

## 10. SAML

Use a maintained SAML library and metadata-based configuration.

Implement:

- SP metadata endpoint
- assertion consumer service
- single logout only when fully tested
- signed assertion/response requirements
- audience, recipient, destination, InResponseTo, time validation
- certificate rollover
- encrypted assertion policy when required

Store IdP metadata/certificate safely and validate XML securely against signature-wrapping and entity-expansion attacks.

Admin GUI:

1. Settings > Authentication > Add provider.
2. Choose SAML.
3. Upload/paste IdP metadata.
4. Display Serviqora ACS and entity ID.
5. Configure attribute mappings.
6. Test connection with administrator.
7. Keep local break-glass access until SSO is proven.
8. Enforce SSO only after recovery procedure is tested.

## 11. SCIM 2.0 provisioning

Serviqora acts as SCIM service provider for customer identity systems.

Create:

```text
backend/app/scim/
├── models.py
├── schemas.py
├── filters.py
├── routes.py
├── users.py
├── groups.py
└── auth.py
```

Required endpoints:

```text
/SCIM/v2/ServiceProviderConfig
/SCIM/v2/Schemas
/SCIM/v2/ResourceTypes
/SCIM/v2/Users
/SCIM/v2/Groups
```

Support:

- create user
- get by ID
- filter by userName/externalId
- list/pagination
- PATCH user
- `active=false` soft deprovision
- create/update groups
- group membership add/remove

SCIM bearer tokens/credentials are tenant-specific, stored hashed or in secure reference, rotatable, and rate limited.

## 12. Configure Entra provisioning through GUI

1. In Entra admin center, open **Enterprise applications**.
2. Create/select the Serviqora enterprise application.
3. Open **Provisioning**.
4. Choose automatic provisioning/custom SCIM integration according to the current UI.
5. Enter Serviqora SCIM tenant URL.
6. Enter the generated tenant SCIM secret/token.
7. Select **Test Connection**.
8. Configure attribute mappings.
9. Scope provisioning to assigned users/groups for test.
10. Start provisioning on demand for one test user.
11. Review provisioning logs.
12. Test update, disable, reactivate, and group membership.
13. Only then enable scheduled provisioning.

## 13. Identity security tests

- issuer/audience/nonce/state failures
- replayed authorization response
- email changed at provider does not relink wrong account
- duplicate external subject conflict
- unverified domain denied
- SAML signature wrapping test corpus
- expired/not-yet-valid assertion
- SCIM pagination/filter compliance
- SCIM deprovision revokes sessions
- group role mapping cannot grant Owner unless explicit policy
- tenant A provider cannot authenticate into tenant B
- break-glass access is logged and protected

# Part B - SaaS control plane

## 14. Control-plane boundary

The control plane manages tenant lifecycle, plans, entitlements, billing references, and platform administration. It must not become a bypass around tenant authorization.

Initially it may remain a separate package/database schema in the modular monolith. Consider a separate service only after threat/risk and operational ownership justify it.

## 15. Data model

```text
tenant_provisioning_requests
tenant_lifecycle_events
subscription_plans
plan_features
tenant_subscriptions
feature_entitlements
usage_metric_definitions
usage_records
usage_aggregates
trial_periods
billing_accounts
billing_provider_references
platform_admin_actions
support_access_grants
```

Tenant lifecycle:

```text
PENDING -> PROVISIONING -> ACTIVE -> SUSPENDED -> CLOSING -> DELETED
                                -> FAILED
```

Hard deletion occurs only after retention, legal hold, export, and recovery policies are satisfied.

## 16. Tenant provisioning workflow

1. validate signup/order/admin request
2. reserve organization slug/domain
3. create organization and owner invitation
4. apply plan entitlements
5. create default settings/projects when configured
6. provision identity configuration placeholder
7. emit lifecycle event
8. notify owner
9. mark active only after all mandatory steps succeed

Use workflow state and idempotency. Retrying must not create a second tenant.

## 17. Platform admin

Create a separate platform-admin authorization plane. Do not add a simple `is_superuser` field and let it bypass all queries invisibly.

Support-access model:

- reason/ticket required
- tenant approval where policy requires
- time-bound grant
- least privilege
- prominent UI banner
- full audit
- no access to secrets
- revocation and review

## 18. Feature entitlements

Every commercial feature check uses an entitlement service:

```text
feature_enabled(organization_id, feature_key)
limit(organization_id, limit_key)
```

Examples:

```text
request.attachments
request.email_channel
incident.major
assets.max_records
ai.summary
ai.monthly_tokens
agents.max_count
storage.max_bytes
```

Backend is authoritative. Frontend uses entitlement response only for UX.

Cache entitlements with organization/version key and fast invalidation.

## 19. Usage metering

Use outbox-derived immutable usage events:

- active agent seat/day or billing-period definition
- attachment bytes
- notification count
- automation executions
- AI tokens
- indexed knowledge/assets

Define:

- metric unit
- event source
- dedup key
- aggregation window
- late-event handling
- correction policy
- customer-visible calculation

Do not bill directly from mutable dashboard queries.

## 20. Billing integration

Use provider abstraction:

```text
BillingProvider
- create_customer
- create_subscription
- update_subscription
- record_usage
- create_portal_session
- process_webhook
```

Provider choice requires legal/finance/security review and ADR. Webhooks require signature verification and idempotency.

Never store payment-card data in Serviqora. Use hosted payment/billing provider surfaces.

## 21. Trial, suspension, and deletion

Trial:

- explicit start/end
- entitlements
- reminders
- conversion
- expiration behavior

Suspension:

- login/read-only behavior defined
- background integrations/AI disabled according to policy
- data retained
- owner notification
- reversible

Deletion:

1. owner requests and reauthenticates
2. cooling-off period
3. export option
4. legal hold check
5. deactivate integrations/tokens
6. delete/cryptographically erase according to policy
7. retain minimum audit evidence as permitted
8. record completion

# Part C - Security engineering and software supply chain

## 22. GitHub security GUI

In repository GitHub settings:

1. Open **Settings > Security/Advanced Security** according to current plan/UI.
2. Enable Dependency graph and Dependabot alerts/updates.
3. Enable secret scanning and push protection when available.
4. Enable code scanning.
5. Configure access to alerts.
6. Open **Security** tab and assign remediation owners.
7. Configure branch/ruleset protection for security checks.

Features depend on repository visibility and GitHub organization licensing.

## 23. Add security workflows

Create/update:

```text
.github/workflows/codeql.yml
.github/workflows/dependency-review.yml
.github/workflows/container-security.yml
.github/workflows/dast.yml
.github/dependabot.yml
```

Pipeline stages:

- Python and JavaScript dependency audit
- CodeQL/SAST
- secret scan/push protection
- IaC scan
- container image scan
- license policy
- SBOM generation
- image signing and provenance/attestation
- DAST against ephemeral test environment

Do not upload secrets or production data to scanners.

## 24. Container supply chain

1. build image from pinned major/base strategy
2. generate SBOM
3. scan image
4. fail based on approved severity/exploitability policy
5. sign image with keyless/OIDC or approved signing identity
6. create provenance attestation
7. push immutable digest to ACR
8. deploy by digest in higher environments
9. verify signature/admission policy when platform supports it

Record base-image update SLA and emergency patch process.

## 25. Threat modelling

Create/update threat models for:

- tenant isolation
- authentication/SCIM
- support access
- attachments
- automation/webhooks
- AI
- billing
- public Status
- Azure platform

Track mitigations as engineering work with owner and due date.

## 26. Vulnerability management

Define severity SLA, for example organization-approved windows. Include:

- triage
- exploitability/context
- owner
- fix/backport
- test
- deployment
- verification
- exception with expiry

Run dependency updates in small reviewed pull requests, not uncontrolled bulk upgrades.

# Part D - Reliability, performance, backup, and DR

## 27. Define SLIs and SLOs

Examples:

- API availability
- customer portal availability
- p95/p99 latency
- successful request creation
- notification delivery latency
- worker/outbox age
- Status publication latency
- data durability

Create:

```text
docs/sre/SLOs.md
docs/sre/ERROR-BUDGET-POLICY.md
docs/sre/ALERT-CATALOG.md
```

SLOs must define measurement window, exclusions, data source, target, and owner.

## 28. Load and performance tests

Use an approved tool such as k6 or Locust. Create scenarios:

- login/session refresh
- portal browse/search
- request create/comment/transition
- agent queue filters
- attachment upload
- incident update
- automation burst
- AI recommendation within quota

PowerShell example with a containerized k6 test when implemented:

```powershell
podman run --rm -i grafana/k6 run - < tests\performance\request-flow.js
```

Use synthetic data in a dedicated environment. Establish thresholds and investigate database/query plans.

## 29. Capacity and scaling tests

Azure Container Apps:

1. set test min/max replicas
2. generate controlled load
3. inspect revision replicas and HTTP scale metrics
4. verify database connection pool remains safe
5. verify worker backlog drains
6. test scale-to-min and recovery

Do not increase replica counts without checking PostgreSQL connection limits.

## 30. Backup policy

Include:

- Azure PostgreSQL automated backup/PITR
- Blob soft delete/versioning/retention as approved
- configuration/IaC in Git
- Key Vault recovery controls
- search index rebuild procedure
- external provider configuration inventory

Do not claim a backup works until restore is tested.

## 31. PostgreSQL restore drill through Azure portal

Use a non-production environment.

1. Open the PostgreSQL Flexible Server.
2. Review backup retention and earliest restore point.
3. Choose the restore operation according to current portal UI.
4. Restore to a new server name and selected point in time.
5. Keep source server unchanged.
6. Connect a temporary validation Container App/Job or approved client through private network.
7. Run integrity checks and application smoke tests.
8. Record actual recovery time and data point.
9. Delete restored drill server after evidence is captured.

CLI pattern should follow current Azure Flexible Server restore commands and documentation; verify command group before running.

## 32. Disaster-recovery design

Define:

- RTO and RPO per tier
- regional dependency inventory
- DNS/front-door failover
- PostgreSQL geo-recovery/read replica strategy where supported and justified
- Blob redundancy
- Key Vault and identity dependencies
- Container images/IaC availability
- search/AI rebuild/failover
- communication and Status plan

Create `docs/sre/DISASTER-RECOVERY-PLAN.md` and run tabletop plus technical exercises.

## 33. Failure exercises

Dev/stage only:

- stop backend revision
- corrupt/revoke connector credential
- pause worker
- introduce database connection exhaustion
- simulate region/service dependency outage
- restore database
- redeploy from immutable images/IaC

Measure detection, alerting, recovery, and customer communication.

# Part E - Privacy, retention, audit, and compliance

## 34. Data inventory

Create:

```text
docs/compliance/DATA-INVENTORY.md
docs/compliance/DATA-FLOW-MAP.md
docs/compliance/RETENTION-SCHEDULE.md
docs/compliance/SUBPROCESSOR-INVENTORY.md
```

For each data type record:

- source
- purpose
- tenant ownership
- sensitivity
- storage
- encryption
- retention
- access roles
- export/delete method
- subprocessors/regions

## 35. Retention engine

Tables/configuration:

```text
retention_policies
retention_jobs
legal_holds
deletion_records
```

Worker:

1. identify eligible records
2. exclude legal hold
3. generate preview/count
4. execute approved anonymize/delete/archive action
5. record evidence without retaining deleted content
6. retry and alert failures

## 36. Data-subject/tenant requests

Implement workflows for:

- access/export
- correction
- deletion where legally applicable
- restriction
- tenant full export

Use authenticated, authorized requests and asynchronous export generation. Exports use encrypted time-limited storage links and audit.

## 37. Audit export

Provide append-only, tenant-scoped export with:

- event time
- actor
- action
- target
- result
- correlation ID
- source IP/device metadata according to policy

Protect against spreadsheet formula injection in CSV. Support signed/hashed export manifest if required.

## 38. Compliance readiness

SOC 2/ISO 27001 readiness is a program, not a checkbox. Map controls to evidence:

- access reviews
- change management
- incident response
- vulnerability management
- backups/restores
- logging/monitoring
- vendor risk
- secure SDLC
- business continuity

Do not claim certification until an authorized certification/audit process is completed.

# Part F - Production readiness and go-live

## 39. Environment protections in GitHub

Create `dev`, `test`, `stage`, `prod` environments.

For production:

- required reviewers
- protected branch/tag
- limited deployment branches
- OIDC identity scoped to environment/repository
- no shared static Azure secret
- change record reference required in deployment workflow input if policy requires

## 40. Production deployment gates

- approved release notes
- migrations reviewed and tested on production-like data volume
- backup/restore verified
- security scan pass/approved exceptions
- performance threshold pass
- SLO/alerts/runbooks ready
- rollback artifact and revision known
- support/on-call coverage ready
- customer communication ready

## 41. Manual enterprise acceptance

### SSO

1. Configure Entra provider for test tenant.
2. Test admin sign-in.
3. Test normal user.
4. Test denied/unassigned user.
5. Enforce SSO.
6. Test break-glass recovery.

### SCIM

1. Provision user/group.
2. Update attributes.
3. Add/remove group membership.
4. Disable user.
5. Verify session revocation and access removal.
6. Reactivate.

### Entitlements

1. Apply plan to tenant.
2. Verify enabled/disabled features in API and UI.
3. Exceed a safe dev limit.
4. Verify graceful limit response.
5. Upgrade/downgrade plan and invalidate cache.

### DR

1. execute restore drill
2. deploy app against restored database
3. validate critical workflows
4. record RTO/RPO
5. complete after-action review

## 42. PowerShell validation

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
alembic upgrade head
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app

Set-Location ..\frontend
npm ci
npm run test
npm run lint
npm run build

Set-Location ..
az bicep build --file infrastructure/azure/bootstrap.bicep
az bicep build --file infrastructure/azure/workload.bicep
```

Run security/performance workflows through GitHub Actions and store reports as controlled artifacts.

## 43. Common failures

### User signs into wrong tenant

Use issuer/external tenant ID plus configured provider/organization mapping. Do not route by email domain alone after authentication.

### SCIM disables user but access remains

Deprovisioning must deactivate membership/user according to policy and revoke sessions/cache/entitlements promptly.

### Feature hidden in UI but API works

Backend entitlement enforcement is missing. Treat as authorization/commercial-control defect.

### Usage duplicates after retry

Usage event requires immutable event ID/dedup key. Aggregation must be replay safe.

### Restore succeeds but app fails

Check migration version, Key Vault/database URL, private DNS/network, extensions, and external dependencies. Restore drill must include application validation.

### Security pipeline produces too many ignored alerts

Tune with documented risk, owner, and expiry. Do not blanket-disable a scanner or severity.

## 44. Rollback

- identity: disable provider enforcement, use protected break-glass local admin, preserve external identity mappings
- SCIM: pause provisioning, revoke tenant token, reconcile changes before resume
- entitlements: activate previous plan/entitlement version
- billing: stop provider mutation, process webhook backlog after idempotency verification
- release: route Container Apps traffic/revision to known-good version
- database: use forward fix or tested restore according to incident severity

## 45. Definition of done

- [ ] Entra OIDC works with secure validation and managed secret storage.
- [ ] SAML configuration and certificate rollover are tested if offered.
- [ ] SCIM Users/Groups comply with required operations.
- [ ] Deprovision revokes access and sessions.
- [ ] Tenant provisioning is idempotent and stateful.
- [ ] Plans and entitlements are enforced server-side.
- [ ] Usage metering is replay safe and auditable.
- [ ] Billing avoids card-data handling.
- [ ] GitHub security, SAST, dependencies, secrets, containers, IaC, SBOM, signing, and provenance are enforced according to policy.
- [ ] SLOs and alert catalog exist.
- [ ] Load/capacity tests pass.
- [ ] Backup and restore drills meet recorded RTO/RPO.
- [ ] DR plan and exercises exist.
- [ ] Privacy export/delete/retention/legal hold controls exist.
- [ ] Audit exports are secure.
- [ ] Production readiness review passes.

## 46. Official references

- Entra app registration: https://learn.microsoft.com/entra/identity-platform/quickstart-register-app
- Entra SCIM overview: https://learn.microsoft.com/entra/identity/app-provisioning/scim-support-in-entra-id
- Develop a SCIM endpoint: https://learn.microsoft.com/entra/identity/app-provisioning/use-scim-to-provision-users-and-groups
- GitHub security settings: https://docs.github.com/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-security-and-analysis-settings-for-your-repository
- Azure PostgreSQL point-in-time restore: https://learn.microsoft.com/azure/postgresql/samples/sample-point-in-time-restore

## 40. Copilot/Claude execution prompt

```text
Implement one approved Phase 7 control-plane or enterprise workstream only: Entra SSO, SCIM, tenant provisioning, entitlements, metering, billing integration, supply-chain security, SLOs, backup/restore/DR, privacy, or compliance evidence. Start with a threat and failure analysis. Define models, migrations, APIs, admin UI, Azure/GitHub configuration, least-privilege identities, audit evidence, tests, operations, rollback, and break-glass procedure. Never make an external identity or billing provider the sole owner of Serviqora tenant state. For destructive privacy or tenant operations, require approval, idempotency, retention policy, and restore-aware testing.
```

