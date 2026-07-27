# System architecture

```text
Browser
  -> React web application
  -> FastAPI REST API
       -> identity and access
       -> organizations
       -> service projects and request types
       -> service requests and workflow
       -> comments and audit
  -> PostgreSQL
```

The refresh cookie is HttpOnly. Access tokens are short lived and held in application state. Refresh-token identifiers are one-way hashed in PostgreSQL, allowing rotation and revocation.

Current queues are query-backed views of requests. A future worker and transactional outbox will deliver email, webhooks, automation, indexing, and analytics without coupling them to request transactions.
