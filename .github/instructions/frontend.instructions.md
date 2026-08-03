---
applyTo: "frontend/**/*.{ts,tsx}"
---
Use strict TypeScript. Keep server state in TanStack React Query and authentication/session state in the existing Redux slice unless an approved refactor says otherwise. Render controls according to role, but never treat UI hiding as authorization. Include loading, empty, error, keyboard, and accessibility states. Keep API types aligned with backend schemas.
