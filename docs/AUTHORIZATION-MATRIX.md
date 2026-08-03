# Authorization matrix

## Purpose

This document is the mandatory authorization reference for every Serviqora API, background job, UI control, report, export, and automation action. Frontend visibility is convenience only; the backend must enforce every rule.

## Roles

- **Owner**: tenant owner; may administer the organization and all projects.
- **Admin**: delegated organization administrator.
- **Agent**: fulfils requests and performs operational work in permitted projects.
- **Approver**: reviews approval tasks assigned to them.
- **Customer**: submits and follows requests through the customer portal.

## Core matrix

| Action | Owner | Admin | Agent | Approver | Customer |
|---|---:|---:|---:|---:|---:|
| View organization settings | Yes | Yes | No | No | No |
| Manage members and roles | Yes | Yes | No | No | No |
| Create or configure service project | Yes | Yes | No | No | No |
| Create request type | Yes | Yes | Project permission | No | No |
| Submit request | Yes | Yes | Yes | Yes | Yes |
| View all project requests | Yes | Yes | Project permission | Assigned approval only | No |
| View own or participating request | Yes | Yes | Yes | Assigned approval | Yes |
| Assign request | Yes | Yes | Project permission | No | No |
| Add public reply | Yes | Yes | Project permission | Approval comment only | Own/participating request |
| Add internal note | Yes | Yes | Project permission | Explicit permission only | Never |
| Perform workflow transition | Yes | Yes | Allowed transition | Approval transition only | Customer transitions only |
| View audit history | Yes | Yes | Project permission | Approval record only | Customer-safe history only |
| Export organization data | Yes | Admin permission | No | No | Own data only |
| Configure automation/integration | Yes | Yes | Explicit permission | No | No |
| View billing/subscription | Yes | Billing permission | No | No | No |

## Mandatory tenant rules

1. Derive organization context from the authenticated membership or trusted server-side route relationship.
2. Never authorize solely from an `organization_id`, `project_id`, or object ID sent by the browser.
3. Return `404` instead of exposing the existence of an object in another tenant where appropriate.
4. Apply tenant filters to queries, counts, search, caches, reports, exports, events, jobs, object-storage paths, and AI retrieval.
5. Re-check authorization inside background workers; do not assume the enqueueing request remains authoritative.

## Public and internal information

Customer-visible responses may include public comments, customer-safe status history, request fields intended for the portal, and approved attachments. They must exclude internal notes, agent-only fields, automation diagnostics, private audit payloads, secret references, internal attachment metadata, and other customers' identities unless explicitly shared.

## Implementation checklist

For every new action:

1. Add an authorization policy or service method.
2. Add a positive test for each permitted role.
3. Add a negative test for each denied role.
4. Add a cross-tenant test using a valid object ID from another organization.
5. Add a frontend role-visibility test.
6. Record a security-relevant audit event.
7. Update this matrix and the phase guide.

## Test naming convention

```text
test_<role>_can_<action>
test_<role>_cannot_<action>
test_cross_tenant_<action>_is_denied
test_customer_response_excludes_<internal_field>
```
