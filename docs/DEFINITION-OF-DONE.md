# Definition of done

A Serviqora work item is not complete merely because code compiles or a page appears.

## Product and design

- Acceptance criteria are explicit and demonstrated.
- User and operational outcomes match the phase guide.
- Architecture and security implications were reviewed.
- No placeholder is described as implemented functionality.

## Data and backend

- Tenant ownership is explicit.
- Schema changes have an Alembic migration.
- API contracts are typed and documented.
- Authorization is enforced server-side.
- Audit, correlation, telemetry, and error behaviour are included.
- Concurrency, idempotency, and transaction boundaries are considered.

## Frontend

- Loading, empty, success, validation, forbidden, not-found, and failure states exist.
- Role-aware controls match backend authorization.
- Accessibility basics are verified: keyboard access, labels, focus, contrast, and announcements.
- No secret or privileged information is exposed to the browser.

## Tests

- Unit/integration/component tests cover the changed behaviour.
- Positive, negative, and cross-tenant authorization tests pass.
- The relevant end-to-end journey passes.
- Regression tests reproduce every fixed defect.
- Lint, type checks, and production build pass.

## Operations and security

- Logs do not contain secrets or sensitive payloads.
- Metrics/alerts/runbook changes are included where needed.
- Migration, deployment, and rollback have been exercised in a safe environment.
- Dependency, container, and IaC changes have been scanned.
- Cost and capacity implications are understood.

## Documentation and review

- Phase guide, API contract, status matrix, and runbook are updated.
- Copilot/Claude output was manually reviewed.
- `git diff --check` is clean.
- Pull-request checks pass and required approvals are recorded.
- Implementation status is changed to **Implemented** only after all applicable criteria pass.
