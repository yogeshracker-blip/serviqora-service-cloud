# Release strategy

## Environments

```text
local-compose -> local-kind -> Azure dev -> Azure test -> Azure stage -> Azure prod
```

Local Kind is a learning/manifest-validation environment; it is not a substitute for Azure production validation.

## Version control

- One bounded branch per work item.
- Pull request into the protected integration branch.
- Release candidates are immutable commits/images.
- Production uses tagged, digest-pinned images.

## Database releases

Prefer backward-compatible expand-and-contract migrations:

1. add new nullable/compatible schema;
2. deploy code that supports old and new forms;
3. backfill safely;
4. switch reads/writes;
5. remove obsolete schema in a later release.

Never depend on an emergency database downgrade for destructive migrations. Prepare a forward-fix and restore plan.

## Deployment sequence

1. CI checks and security evidence pass.
2. Build and scan images.
3. Deploy migration Job.
4. Verify migration.
5. Deploy application revision with no/limited traffic.
6. Run smoke and synthetic tests.
7. Shift traffic gradually where supported.
8. Observe errors, latency, saturation, and business checks.
9. Complete or roll back within the approved window.

## Rollback

Application rollback uses the previous image/revision. Database rollback depends on the migration design; prefer compatibility and forward fixes. Record trigger thresholds, responsible approver, commands, and data implications before deployment.

## Release evidence

- commit and image digest;
- migration revision;
- test/scan/SBOM results;
- Bicep what-if/deployment output;
- approval;
- smoke results;
- monitoring window;
- rollback outcome;
- release notes.
