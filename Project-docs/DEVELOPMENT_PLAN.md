# Serviqora Service Cloud development plan

The short roadmap has been replaced by an executable Phase 0-8 implementation program.

## Authoritative guides

Start with:

- `docs/development-plan/00-MASTER-DEVELOPMENT-SEQUENCE.md`
- `docs/development-plan/README.md`

The phase sequence is:

```text
Phase 0   Local baseline, Git, CI, documentation, and developer workflow
Phase 1   Stabilize the current Serviqora Request foundation
Phase 1.5 Local Kubernetes learning with Podman Desktop and Kind
Phase 2   Production-mature Serviqora Request and Azure development deployment
Phase 3   Incident, Problem, Change, and Service Catalog
Phase 4   Knowledge and Assets/CMDB
Phase 5   Automation, integrations, observability, on-call, and Status
Phase 6   AI and AIOps with governance and evaluation
Phase 7   Enterprise SaaS, security, reliability, compliance, and commercial readiness
Phase 8   Container Apps hardening and optional production AKS evolution
```

Every guide contains PowerShell and GUI procedures, required repository changes, data/API/UI design, tests, security gates, troubleshooting, rollback, Copilot/Claude prompts, and completion criteria.

## Current implementation boundary

The repository contains a Serviqora Request MVP foundation and Azure/Compose baselines. It does not yet implement the production-maturity, ITSM, Knowledge, Assets, Automation, Status, AI, enterprise SaaS, or AKS capabilities described in later phases.

Use `docs/IMPLEMENTATION-STATUS-MATRIX.md` as the source of truth and update it only after the definition of done is satisfied.

## Engineering controls

Before implementing any phase, also read:

- `docs/FEATURE-DEPENDENCY-MAP.md`
- `docs/AUTHORIZATION-MATRIX.md`
- `docs/TEST-STRATEGY.md`
- `docs/SECURITY-CONTROL-MATRIX.md`
- `docs/DEFINITION-OF-DONE.md`
- `.github/copilot-instructions.md`
