# Phase 5 - Automation, integrations, observability, on-call, and Serviqora Status

## 1. Objective

Turn Serviqora into an operational platform that reacts to events reliably, connects to external systems, exposes actionable telemetry, supports escalation/on-call, and publishes controlled service-status communications.

## 2. Prerequisite gate

- transactional outbox and worker from Phase 2 are stable
- shared work-item kernel exists
- Incident/Problem/Change/Catalog are implemented
- Knowledge and Assets are available for context
- all connectors can use Key Vault references and tenant-scoped authorization

## 3. Implementation order

```text
5.1 Event contract and automation rule engine
5.2 Durable action execution, retries, idempotency, and dead letter
5.3 Connector framework and webhooks
5.4 Azure Monitor/Application Insights and developer integrations
5.5 OpenTelemetry logs, metrics, and traces
5.6 On-call schedules and escalation
5.7 Serviqora Status
5.8 Operational dashboards, runbooks, and chaos/failure tests
```

## 4. Branch sequence

```powershell
git switch main
git pull
git switch -c feat/phase-5-automation-engine
```

Later branches:

```text
feat/phase-5-connectors
observability/phase-5-opentelemetry
feat/phase-5-on-call
feat/phase-5-status
```

# Part A - Serviqora Automate

## 5. Define the event envelope

Create:

```text
backend/app/events/envelope.py
backend/app/events/catalog.py
backend/app/events/schema_registry.py
```

Every event must include:

```json
{
  "event_id": "uuid",
  "event_type": "request.created.v1",
  "occurred_at": "2026-...Z",
  "organization_id": "uuid",
  "actor": {"type": "USER", "id": "uuid"},
  "aggregate": {"type": "REQUEST", "id": "uuid", "key": "ITH-123"},
  "correlation_id": "...",
  "causation_id": "...",
  "payload": {},
  "schema_version": 1
}
```

Rules:

- event type and schema version are immutable
- payload excludes secrets and unnecessary personal data
- tenant ID is mandatory for tenant events
- correlation and causation enable traceability and loop detection

Create a documented event catalog under `docs/EVENT-CATALOG.md`.

## 6. Automation data model

```text
automation_rules
- id
- organization_id
- name
- description
- status (DRAFT, ACTIVE, DISABLED, ARCHIVED)
- trigger_type
- trigger_configuration JSON
- condition_tree JSON
- version
- created_by_id
- published_at

automation_rule_versions
- immutable snapshot of trigger, conditions, actions

automation_actions
- rule_version_id
- sequence/group
- action_type
- configuration JSON
- continue_on_failure

automation_executions
- id
- organization_id
- rule_id
- rule_version
- trigger_event_id
- status
- started_at
- completed_at
- idempotency_key
- failure_summary

automation_execution_steps
- execution_id
- action_id
- status
- attempts
- started_at
- completed_at
- safe_input
- safe_output
- last_error
```

Unique `(rule_id, trigger_event_id)` or equivalent idempotency constraint prevents duplicate execution.

## 7. Trigger types

Implement in order:

1. domain event
2. scheduled cron/time
3. SLA warning/breach
4. inbound webhook
5. manual administrator test

Initial domain triggers:

- request created/updated/transitioned
- incident declared major/resolved
- change approval requested/decided
- asset lifecycle changed
- knowledge review due

## 8. Condition language

Use a constrained expression tree:

```json
{
  "all": [
    {"field": "work_item.priority", "operator": "in", "value": ["CRITICAL", "HIGH"]},
    {"field": "work_item.assignment_group_id", "operator": "is_null"}
  ]
}
```

Allow-list:

- fields by event type
- operators by data type
- maximum nesting/depth
- maximum list length

Do not use Python `eval`, JavaScript execution, SQL fragments, Jinja expressions with unrestricted object access, or user-provided code.

## 9. Action types

Implement in this order:

1. assign work item
2. set allowed field
3. add internal note
4. add public comment with strict audience policy
5. transition work item
6. create linked task/work item
7. send notification
8. call approved webhook connector
9. request approval
10. delay/wait state

Every action handler must define:

- authorization/system principal semantics
- validation
- idempotency strategy
- retryability classification
- audit behavior
- compensation/rollback possibilities

## 10. Backend package

```text
backend/app/automation/
├── models.py
├── schemas.py
├── routes.py
├── policies.py
├── compiler.py
├── evaluator.py
├── executor.py
├── actions/
│   ├── assignment.py
│   ├── field_update.py
│   ├── comment.py
│   ├── transition.py
│   ├── notification.py
│   └── webhook.py
└── triggers/
```

Use the existing outbox/worker. Do not create a second unrelated queue system.

## 11. Automation API

```text
POST   /api/v1/automation/rules
GET    /api/v1/automation/rules
GET    /api/v1/automation/rules/{id}
PATCH  /api/v1/automation/rules/{id}/draft
POST   /api/v1/automation/rules/{id}/validate
POST   /api/v1/automation/rules/{id}/publish
POST   /api/v1/automation/rules/{id}/enable
POST   /api/v1/automation/rules/{id}/disable
POST   /api/v1/automation/rules/{id}/test
GET    /api/v1/automation/executions
GET    /api/v1/automation/executions/{id}
POST   /api/v1/automation/executions/{id}/retry
```

Test endpoint must not mutate real records unless an explicit dry-run/test record policy says so.

## 12. Frontend automation builder

```text
frontend/src/pages/automation/AutomationRulesPage.tsx
frontend/src/pages/automation/AutomationRuleBuilderPage.tsx
frontend/src/pages/automation/AutomationExecutionPage.tsx
frontend/src/features/automation/
```

GUI acceptance:

1. Admin opens **Automate > Rules**.
2. Selects **Create rule**.
3. Chooses trigger `request.created`.
4. Adds condition priority = Critical.
5. Adds action assign to Major Incident team.
6. Adds internal note.
7. Runs validation.
8. Runs dry-run with sample event.
9. Publishes and enables version.
10. Creates matching request.
11. Opens execution history and verifies steps.
12. Disables rule and confirms no future execution.

## 13. Loop prevention

Automation can cause events that trigger automation.

Controls:

- causation chain
- maximum automation depth
- per-rule re-entry policy
- execution budget per original event
- time-window loop detection
- explicit `ignore_changes_by_automation` option

Create a test where Rule A and Rule B would loop; assert bounded termination and visible failure.

## 14. Failure and retry design

Classify errors:

- validation/permanent: no retry
- authorization/permanent: no retry and alert
- transient provider/network: retry with exponential backoff and jitter
- rate limit: honor retry-after
- unknown: bounded retry then dead letter

Provide administrator controls to inspect and retry after correction. Retrying must remain idempotent.

# Part B - Connector framework

## 15. Connector data model

```text
connectors
- id
- organization_id
- connector_type
- name
- status
- configuration_safe JSON
- secret_reference
- created_by_id
- last_tested_at
- health_status

connector_deliveries
connector_webhook_endpoints
connector_webhook_receipts
connector_rate_limit_state
```

Secrets are stored in Azure Key Vault or an approved local secret mechanism. Database stores reference IDs, never raw production secrets.

## 16. Connector interface

```text
test_connection()
execute(operation, payload, idempotency_key)
verify_webhook(request)
normalize_inbound(payload)
health_check()
```

Each connector defines scopes/permissions required and data sent externally.

## 17. Generic outbound webhook connector

Implementation:

1. admin enters destination URL and authentication mode
2. validate HTTPS in non-local environments
3. store secret in Key Vault
4. sign request with HMAC or approved auth
5. include event ID/idempotency key
6. enforce allow-list/SSRF controls
7. send with timeout
8. record safe response metadata
9. retry transient failures

SSRF controls:

- block loopback/link-local/private ranges unless explicitly approved for private integration
- resolve DNS safely and re-check
- block cloud metadata endpoints
- restrict schemes and ports
- limit redirects
- egress policy at network layer

## 18. Generic inbound webhook

1. generate endpoint ID and secret
2. verify signature and timestamp
3. rate limit
4. limit payload size
5. store receipt hash/provider ID
6. deduplicate
7. enqueue normalized event
8. return quickly
9. process asynchronously

Never perform a full automation chain within the inbound HTTP request.

## 19. Azure Monitor and Application Insights connector

### Suggested inbound flow

```text
Azure Monitor alert rule
 -> Action Group webhook
 -> Serviqora signed integration endpoint
 -> normalized alert event
 -> dedup/correlation
 -> create/update Incident
 -> optional Status/notification automation
```

### Azure portal GUI

1. Open **Monitor**.
2. Select **Alerts > Action groups**.
3. Create or select a development action group.
4. Add a Webhook or Secure Webhook action according to the connector design.
5. Use the Serviqora dev integration URL.
6. Store/verify authentication as supported.
7. Create a test metric/log alert.
8. Trigger a controlled alert.
9. Open Serviqora connector receipts and Incident queue.
10. Verify one alert creates one incident or updates the correct correlated incident.

### Correlation keys

Use provider alert ID, rule ID, target resource ID, condition, and lifecycle state. Preserve fired/resolved updates.

## 20. GitHub and Azure DevOps connectors

Initial operations:

- link issue/work item to Serviqora record
- create issue/work item from approved action
- receive deployment/build webhook
- link change to deployment
- update change validation evidence

Use GitHub App/OAuth or approved identity model rather than personal access tokens for production. Azure DevOps uses an approved app/service connection model. Document minimum scopes.

# Part C - Observability

## 21. OpenTelemetry architecture

```text
Frontend browser telemetry where approved
Backend FastAPI instrumentation
Worker instrumentation
Database instrumentation
Connector spans
 -> OpenTelemetry pipeline
 -> Application Insights in Azure
 -> optional OTel Collector + Prometheus/Grafana in local Kubernetes lab
```

The repository already includes `azure-monitor-opentelemetry`; extend it consistently.

## 22. Telemetry standards

### Logs

Structured fields:

- timestamp
- severity
- service name/version/environment
- trace ID/span ID
- correlation ID
- organization ID as a controlled identifier
- user/actor ID where justified
- operation name
- work-item type/key
- result/duration

Never log:

- passwords/tokens
- full secrets
- authorization headers/cookies
- private attachment content
- unbounded request bodies
- AI prompts/responses without Phase 6 controls

### Metrics

- HTTP request count/error/latency
- DB query/connection metrics
- worker queue age and throughput
- outbox pending/dead-letter
- automation execution success/failure
- connector delivery success/failure/rate limit
- SLA warnings/breaches
- incident/change counts
- notification delivery

### Traces

Trace:

```text
HTTP request
 -> service/domain operation
 -> database
 -> outbox write
 -> worker handling
 -> external connector
```

Propagate correlation/trace context through outbox metadata.

## 23. Local Compose observability lab

Add optional profile/services in a separate file such as `docker-compose.observability.yml`:

- OpenTelemetry Collector
- Prometheus
- Grafana

Do not make heavy observability services mandatory for every developer startup.

Example commands:

```powershell
podman compose -f docker-compose.yml -f docker-compose.observability.yml up --build -d
podman compose -f docker-compose.yml -f docker-compose.observability.yml ps
```

GUI:

- Grafana: inspect Serviqora API/worker dashboard
- Prometheus: verify targets and query metrics
- Collector logs: verify export without secret leakage

## 24. Local Kubernetes observability lab

After Phase 1.5 baseline:

1. create a dedicated observability namespace
2. use Helm charts with pinned reviewed versions
3. install Prometheus/Grafana or an approved lightweight stack
4. add ServiceMonitor/PodMonitor only if the operator exists
5. expose Grafana through port-forward, not public ingress
6. import Serviqora dashboard

Commands vary by selected chart/version and must be recorded in a separate lab document at implementation time.

## 25. Azure Application Insights GUI

1. Open Application Insights.
2. Select **Application map** and verify frontend/API/worker/external dependency shape.
3. Select **Performance** and find slow operations.
4. Select **Failures** and group exceptions.
5. Select **Live Metrics** during controlled test.
6. Select **Logs** and query by correlation ID.
7. Create Workbook/dashboard for Request/Incident/Automation health.
8. Create alert rules for error rate, dead letters, queue age, and unavailable replicas.

Telemetry sampling must preserve critical errors/audit signals and avoid uncontrolled cost.

# Part D - On-call and escalation

## 26. Data model

```text
on_call_schedules
on_call_rotations
rotation_participants
schedule_overrides
escalation_policies
escalation_policy_steps
alert_acknowledgements
on_call_notifications
```

Store schedule timezone and generate/resolve actual coverage carefully around DST.

## 27. Escalation flow

```text
Alert/major incident
 -> determine service and escalation policy
 -> notify current primary
 -> wait acknowledgement duration
 -> notify next step
 -> repeat/broadcast according to policy
 -> record acknowledgement and stop future escalation
```

All steps use outbox/worker and idempotent notification deliveries.

## 28. API/UI

Frontend:

```text
frontend/src/pages/on-call/SchedulesPage.tsx
frontend/src/pages/on-call/ScheduleEditorPage.tsx
frontend/src/pages/on-call/EscalationPoliciesPage.tsx
frontend/src/pages/on-call/MyOnCallPage.tsx
```

GUI acceptance:

1. Admin creates schedule timezone.
2. Adds weekly rotation and participants.
3. Adds temporary override.
4. Creates escalation policy.
5. Links policy to service.
6. Triggers test alert.
7. Current on-call user receives notification.
8. User acknowledges.
9. Escalation stops and timeline records acknowledgement.
10. Run a no-acknowledgement test and verify next step.

## 29. Safety

- quiet hours apply only when policy allows; critical escalation may override
- contact data is sensitive
- test mode must be clearly separated from real notifications
- prevent notification storms through deduplication and rate limits
- provide global kill switch and per-tenant disable

# Part E - Serviqora Status

## 30. Status data model

```text
status_sites
status_components
status_component_groups
status_incidents
status_incident_updates
status_maintenances
status_subscribers
status_subscriptions
status_delivery_log
```

A public status record is a curated publication object, not a direct dump of internal incident data.

## 31. Publication workflow

```text
Internal major incident
 -> authorized communications user creates draft public incident
 -> selects affected public components
 -> writes customer-safe update
 -> review/approval if configured
 -> publish
 -> notify subscribers
 -> update component status
 -> resolve public incident
```

Never publish internal notes, personal data, IPs, hostnames, unverified root cause, or security-sensitive detail.

## 32. Public API and frontend

Public routes use a separate rate-limited surface:

```text
GET /status/{site_slug}
GET /status/{site_slug}/incidents
GET /status/{site_slug}/history
POST /status/{site_slug}/subscribe
POST /status/{site_slug}/unsubscribe
```

Admin UI:

```text
frontend/src/pages/status/StatusAdminPage.tsx
frontend/src/pages/status/StatusIncidentEditorPage.tsx
frontend/src/pages/status/StatusMaintenancePage.tsx
```

Public UI can be served by the same frontend initially with strict route/data separation. A separate static deployment can be evaluated later for resilience.

## 33. Scheduled maintenance

1. change is approved and scheduled
2. authorized user creates status maintenance from change
3. selects public components and audience
4. schedules start/end updates
5. worker publishes notifications
6. actual start/completion can be confirmed manually or by approved automation

## 34. Subscriber security

- double opt-in where required
- hashed unsubscribe token
- minimal data retention
- rate limits and abuse controls
- privacy notice
- no tenant cross-list access

## 35. Status GUI acceptance

1. Admin creates status site and branding.
2. Adds components/groups.
3. Links internal services to public components.
4. Creates scheduled maintenance from approved Change.
5. Publishes test incident.
6. Opens public page in incognito window.
7. Confirms only customer-safe information appears.
8. Subscribes a test email.
9. Publishes update and verifies delivery.
10. Resolves and inspects history.

## 36. Operational runbooks

Create:

```text
docs/runbooks/automation-backlog.md
docs/runbooks/dead-letter-recovery.md
docs/runbooks/connector-failure.md
docs/runbooks/telemetry-outage.md
docs/runbooks/on-call-notification-failure.md
docs/runbooks/status-publication-error.md
```

Each includes detection, impact, diagnostic commands, safe remediation, rollback, escalation, and post-incident actions.

## 37. PowerShell validation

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
podman compose up --build -d
podman compose logs --tail 200 worker
```

Test outbox backlog in PostgreSQL with safe queries through a local database tool or `psql`.

## 38. Azure GUI validation

- Container Apps worker replicas and logs
- Application Insights automation/connector traces
- Log Analytics dead-letter queries
- Azure Monitor alert -> action group -> Serviqora Incident flow
- Key Vault connector secret references and IAM
- status frontend ingress/custom domain when configured
- cost impact of telemetry retention and worker replicas

## 39. End-to-end scenarios

```text
automation-request-routing.spec.ts
automation-loop-protection.spec.ts
webhook-idempotency.spec.ts
azure-monitor-incident.spec.ts
on-call-escalation.spec.ts
status-major-incident.spec.ts
scheduled-maintenance.spec.ts
```

## 40. Failure-injection tests

In dev only:

- external webhook timeout
- provider 429
- invalid connector secret
- worker crash after external send but before completion update
- duplicate inbound webhook
- poison automation event
- telemetry exporter unavailable
- on-call primary does not acknowledge
- status notification provider fails

Verify retries, idempotency, dead-letter visibility, and manual recovery.

## 41. Common failures

### Automation updates the same record repeatedly

Inspect causation chain and re-entry settings. Disable rule, record incident, correct condition/action, publish a new version.

### Webhook can access internal addresses

Treat as security incident. Disable connector, review SSRF controls and egress, rotate secrets, inspect logs.

### Trace breaks between HTTP and worker

Persist trace/correlation metadata in outbox and create linked consumer span when worker processes it.

### On-call schedule has a gap

Validate generated coverage for the full upcoming period, including DST and overrides. Prevent publication when policy requires 24x7 coverage and gaps exist.

### Public Status contains internal information

Unpublish/correct immediately, retain audit, notify security/privacy when necessary, and strengthen publication review/tests.

## 42. Rollback

- automation: disable rule/version; preserve execution history
- connector: disable connector and revoke Key Vault secret/credential
- telemetry: fall back to local logs; do not block core transaction on exporter
- on-call: activate prior schedule/policy version
- status: publish correction or unpublish according to policy; do not rewrite audit history

## 43. Definition of done

- [ ] Event envelope/catalog is versioned.
- [ ] Automation rules are draft/validated/versioned/published.
- [ ] Conditions are constrained and safe.
- [ ] Actions are idempotent and audited.
- [ ] Retry/dead-letter/loop protection work.
- [ ] Connector secrets are externalized.
- [ ] Webhooks resist replay, duplicates, and SSRF.
- [ ] Azure Monitor alert integration works in dev.
- [ ] Logs, metrics, and traces correlate across API/worker/connectors.
- [ ] Application Insights dashboards/alerts exist.
- [ ] On-call schedules and escalation are tested.
- [ ] Status publication is customer safe and subscriber controls work.
- [ ] Runbooks and failure-injection tests exist.
- [ ] CI, E2E, and Azure validation are green.

## 36. Copilot/Claude execution prompt

```text
Implement one Phase 5 capability at a time: outbox/event foundation, automation engine, one connector, observability, on-call/escalation, alert ingestion, or Status. First produce a plan with event contracts, idempotency, retries, timeout, dead-letter state, secret references, tenant scope, audit, metrics/traces/logs, APIs, UI, workers, tests, deployment, and rollback. Never execute arbitrary user code or expose connector secrets. Reproduce duplicate delivery and failure scenarios in tests. For OpenTelemetry, keep provider-neutral instrumentation and map it to Application Insights in Azure and Prometheus/Grafana in the Kubernetes lab.
```

