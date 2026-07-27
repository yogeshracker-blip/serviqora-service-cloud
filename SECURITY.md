# Serviqora security policy

## Current controls

- Tenant-scoped organization access checks
- Role-based authorization for owners, administrators, agents, approvers, and customers
- Scrypt password hashing with a unique random salt
- Short-lived access tokens
- Rotating refresh sessions persisted as one-way token-identifier hashes
- Refresh-session revocation on rotation and logout
- HttpOnly refresh cookies
- Explicit workflow-transition validation
- Agent-only internal notes
- Assignee organization-role validation
- Structured audit events
- No real secrets in source-controlled manifests

## Production requirements

Before production use:

1. Set a cryptographically random `SECRET_KEY` through a managed secret store.
2. Set `COOKIE_SECURE=true` and enforce HTTPS.
3. Add email verification, password reset, MFA/passkeys, brute-force protection, and account recovery.
4. Add invitation lifecycle and organization-member administration.
5. Add object-storage malware scanning for attachments.
6. Add rate limiting, WAF policies, dependency scanning, SAST, container scanning, and secret scanning.
7. Add immutable audit-log export and retention controls.
8. Run tenant-isolation, authorization-matrix, concurrency, and penetration tests.
9. Use managed PostgreSQL with encryption, backups, point-in-time recovery, and separate credentials per environment.
10. Establish incident response, key rotation, vulnerability disclosure, and disaster-recovery procedures.

Report suspected vulnerabilities privately to the security contact configured by the Serviqora project owner. Do not include credentials or personal data in public issues.
