# Feature dependency map

```text
Tenant isolation + authorization + audit
  -> invitations and teams
  -> attachments and dynamic forms
  -> queues and SLA engine
  -> notifications and reporting
  -> Incident/Problem/Change/Catalog
  -> Knowledge and Assets
  -> transactional outbox and automation
  -> integrations, observability, on-call, Status
  -> AI retrieval and recommendations
  -> enterprise identity and SaaS control plane
  -> optional AKS platform evolution
```

## Key dependencies

| Feature | Required predecessors |
|---|---|
| Attachments | tenant-safe authorization, storage abstraction, audit |
| SLA engine | business calendar, durable worker, event history |
| Email ingestion | idempotency, threading model, attachment controls, abuse protection |
| Incident | shared work-item concepts, services, priority model, audit |
| Change conflict detection | maintenance windows, services/assets, relationship data |
| Knowledge deflection | published knowledge lifecycle and search |
| Automation | transactional outbox, idempotency, retries, audit |
| AIOps | reliable event ingestion, observability, incident history, evaluation |
| Billing | feature entitlements, usage metering, tenant lifecycle |
| AKS | approved ADR, platform ownership, operational capacity, production requirement |
