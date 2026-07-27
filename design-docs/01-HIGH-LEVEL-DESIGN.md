# High-level design

Serviqora Service Cloud provides one governed service-operations platform for customers, employees, service agents, approvers, and operational leaders.

## Bounded modules

- Identity and Organizations
- Service Projects and Portals
- Serviqora Request
- Workflow and Approvals
- SLA and Business Time
- Notifications and Integrations
- Audit and Compliance
- Incident, Problem, Change, Assets, Knowledge, Automation, AI, and Status roadmap modules

## Design principles

- Tenant first: every business object is owned by an organization.
- Customer request and internal fulfillment are distinct concepts as the product matures.
- Authorization is enforced in the service layer, not only in the UI.
- State transitions are explicit and auditable.
- The database is the system of record.
- Asynchronous side effects require durable delivery.
- Start as a modular monolith and extract services based on evidence.
