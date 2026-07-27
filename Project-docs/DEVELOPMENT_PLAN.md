# Serviqora Service Cloud development plan

## Delivered foundation

- Multi-tenant organization model
- Owner, administrator, agent, approver, and customer role model
- Secure access and refresh-session lifecycle
- Service projects and default request types
- Request portal, queues, workflow, comments, internal notes, and audit history
- React service-operations experience
- Initial Alembic migration
- Docker and Kubernetes baselines
- Backend tests and CI configuration

## Phase 2: Operational maturity

- Organization invitations and member administration
- Agent teams and project membership
- SLA policy engine with business calendars and pause conditions
- Assignment rules, queues, and workload balancing
- Email ingestion and outbound notifications
- Attachments with object storage and malware scanning
- Search, pagination, saved filters, and bulk operations
- PostgreSQL integration and concurrency tests
- Browser end-to-end tests
- Metrics, tracing, dashboards, alerting, backups, and restore tests

## Phase 3: ITSM expansion

- Serviqora Incident and major incidents
- Serviqora Problem and known errors
- Serviqora Change with risk and approvals
- Service catalog and fulfillment orchestration
- Serviqora Knowledge
- Serviqora Assets and configuration relationships

## Phase 4: Automation and intelligence

- Serviqora Automate rule engine
- Webhook and integration framework
- Monitoring and alert ingestion
- On-call schedules and escalation
- Serviqora Status
- Serviqora AI with human approval, evidence, evaluation, and safety controls

## Engineering rules

- Preserve tenant boundaries in schema, queries, logs, caches, and events.
- Add migrations for every schema change.
- Add authorization tests for every new action.
- Prefer a modular monolith until extraction has a measurable operational benefit.
- Use an outbox or equivalent durable pattern before asynchronous integrations.
- Never place secrets in source control.
