---
applyTo: "backend/**/*.py"
---
Use async SQLAlchemy consistently. Keep route handlers thin and place business rules in services or domain modules. Scope tenant data server-side. Add explicit schemas for request and response bodies. Every schema change requires an Alembic migration. Add positive, negative, cross-tenant, and concurrency tests where relevant. Do not expose internal notes or security-sensitive fields in customer responses.
