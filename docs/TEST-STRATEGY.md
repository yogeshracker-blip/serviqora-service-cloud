# Test strategy

## Test pyramid

| Layer | Purpose | Typical tools |
|---|---|---|
| Unit | domain rules, parsers, calculations, policy decisions | Pytest, Vitest |
| Component | React pages/components and API hooks | React Testing Library, MSW |
| Integration | PostgreSQL, Alembic, storage, workers, external adapters | Pytest + PostgreSQL containers/fakes |
| Contract | OpenAPI schemas, events, connector payloads | Schemathesis/custom contract tests |
| End-to-end | critical browser journeys | Playwright |
| Performance | latency, concurrency, capacity, failure behaviour | k6/Locust |
| Security | SAST, dependencies, containers, IaC, DAST, authorization abuse | GitHub security tools and approved scanners |
| Resilience | retry, rollback, restore, failover, degradation | scripted exercises |

## Mandatory validation by change type

### Database change

- Alembic upgrade from the previous revision.
- Alembic downgrade where supported and safe.
- Empty-database bootstrap.
- Existing-data migration fixture.
- PostgreSQL constraint and concurrency tests.

### Authorization change

- Positive role tests.
- Negative role tests.
- Cross-tenant test.
- Customer privacy/response-shape test.
- UI visibility test.

### API change

- Request validation.
- Success response contract.
- Standard error response.
- Pagination/filtering where lists may grow.
- Audit and correlation ID.

### Background job or integration

- Idempotency.
- Retry and timeout.
- Dead-letter/failure state.
- Duplicate delivery.
- Secret redaction.
- Tenant scope.

### Infrastructure change

- Bicep or manifest compilation/rendering.
- Static validation and security scan.
- Development deployment.
- Health check.
- Rollback test.
- Cost-impact review.

## Local commands

```powershell
Set-Location backend
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app

Set-Location ..\frontend
npm ci
npm run lint
npm run build

Set-Location ..
podman compose config
kubectl kustomize k8s/base
az bicep build --file infrastructure/azure/bootstrap.bicep
az bicep build --file infrastructure/azure/workload.bicep
```

## Critical end-to-end journeys

1. Owner registers and creates a workspace.
2. Owner creates a service project and request type.
3. Customer submits a request.
4. Agent receives it in a queue and assigns it.
5. Agent writes an internal note that the customer cannot retrieve.
6. Agent posts a public reply that the customer can retrieve.
7. SLA and audit events are recorded.
8. Agent resolves; customer confirms or reopens.
9. Cross-tenant direct-object access is rejected.

Each later phase adds journeys listed in its guide.

## CI policy

- Pull requests run fast unit, component, lint, type, migration, manifest, and build checks.
- PostgreSQL integration and Playwright suites run on every pull request once stable.
- Scheduled pipelines run dependency, container, IaC, DAST, performance smoke, and restore tests.
- Production deployment requires all mandatory checks and environment approval.

## Evidence

Store test reports, coverage, SBOMs, scan results, deployment evidence, and restore-test evidence as workflow artifacts with retention appropriate to the environment and compliance need.
