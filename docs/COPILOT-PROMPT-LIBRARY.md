# Copilot and Claude prompt library

Use these templates with the relevant phase document open in the workspace.

## Repository onboarding

```text
Do not modify files. Read the master development sequence, the current phase guide, implementation status matrix, dependency map, authorization matrix, test strategy, repository instructions, and relevant source files. Report what is implemented with exact evidence, what the phase requires, gaps, risks, and validation commands. Do not infer that roadmap text is implemented code.
```

## Phase planning

```text
Work in Plan mode only. Produce a reviewable implementation plan for <feature> in Phase <number>. Include exact files, data model, Alembic migration, domain/service logic, API contracts, frontend pages/components, tenant and role rules, audit/telemetry, tests, local validation, Azure/Kubernetes impact, rollback, and acceptance criteria. Do not edit yet.
```

## Database-backed feature

```text
Implement only the approved <feature> slice on branch <branch>. Start with the model and Alembic migration, then service/policy logic, API schemas/routes, frontend experience, tests, telemetry, and docs. Preserve organization scoping. Add positive, negative, and cross-tenant tests. Run the documented checks and report exact results. Do not modify unrelated modules.
```

## Defect investigation

```text
Do not patch immediately. Reproduce <symptom>, identify the root cause with file/symbol evidence, add a failing regression test, propose the smallest safe fix, then implement it. Run focused and full relevant tests. Report why the defect occurred and why the test prevents recurrence.
```

## Security review

```text
Review <feature or diff> for tenant isolation, object-level authorization, internal-note/privacy leakage, secret exposure, injection, unsafe file handling, token/session weaknesses, idempotency, logging of sensitive data, and insecure defaults. Cite exact code locations. Do not change files until the findings and remediation plan are reviewed.
```

## Kubernetes lab

```text
Follow docs/development-plan/03-PHASE-1.5-LOCAL-KUBERNETES.md. Validate the Kustomize render first, then run the provided PowerShell scripts. Do not introduce AKS-specific resources into the local Kind overlay. Report image loading, migration Job status, pod/service/PVC state, probes, events, logs, and port-forward results. Fix only local-lab defects.
```

## Azure deployment

```text
Review the Phase 2/8 guide and infrastructure/azure files. First run Bicep compilation and what-if against <resource group>. Do not deploy until the what-if output, SKU/cost implications, networking, managed identity, Key Vault references, and rollback plan are reviewed. Never place credentials in source or workflow YAML.
```

## Pull-request review

```text
Review this branch as a senior architect and security reviewer. Compare the diff with the phase acceptance criteria and definition of done. Identify correctness, tenant, authorization, migration, concurrency, API compatibility, frontend, test, telemetry, deployment, rollback, and documentation issues. Do not praise generally; provide file-level actionable findings ordered by severity.
```
