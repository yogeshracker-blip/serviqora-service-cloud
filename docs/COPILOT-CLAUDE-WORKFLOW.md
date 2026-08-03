# GitHub Copilot and Claude workflow

## Operating principle

Use the AI agent as an implementation assistant, not as the authority for architecture, security, or completion status. Work on one bounded branch and one acceptance-tested objective at a time.

## VS Code setup

1. Open the repository root in VS Code.
2. Sign in to GitHub and enable GitHub Copilot.
3. Confirm `.github/copilot-instructions.md` is detected.
4. Open Copilot Chat.
5. Select the latest approved Claude Sonnet model available to the account.
6. Start substantial work in **Plan** mode.
7. Switch to **Agent** mode only after reviewing the plan.

## Session sequence

### 1. Onboard

Ask the agent to read the phase guide, status matrix, dependency map, authorization matrix, test strategy, relevant ADRs, and actual source files. It must report current evidence and must not edit.

### 2. Plan

Require:

- exact files to create/change;
- schema and migration plan;
- API/UI changes;
- tenant and role rules;
- tests;
- telemetry/audit;
- deployment/rollback;
- known risks.

### 3. Implement in slices

Recommended slices:

1. model + migration;
2. domain/service + tests;
3. API + contract tests;
4. frontend + component tests;
5. end-to-end test;
6. telemetry/docs/deployment.

Do not accept a single unreviewed repository-wide rewrite.

### 4. Verify independently

Run the documented commands yourself. Review Source Control > Changes. Inspect migrations, authorization filters, generated configuration, dependencies, and secret handling.

### 5. Commit and pull request

Use a small, descriptive commit sequence. In GitHub, review Files changed, Actions checks, security alerts, and deployment evidence before merge.

## Mandatory agent constraints

- No direct work on `main`.
- No secret creation in tracked files.
- No schema change without Alembic.
- No role or tenant change without negative tests.
- No broad dependency upgrade without explicit scope.
- No cloud deployment without explicit environment and approval.
- No claiming tests passed unless commands and outputs are shown.
- No marking roadmap features implemented without code, UI/API where applicable, tests, and documentation.

## Completion report format

The agent must report:

1. files changed;
2. behaviour implemented;
3. migration revision;
4. tests added;
5. commands executed and results;
6. security/tenant decisions;
7. manual GUI checks still required;
8. rollback procedure;
9. known limitations.
