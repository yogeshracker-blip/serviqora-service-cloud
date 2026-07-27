# Phase 1 Mermaid diagrams

These diagrams use conservative Mermaid syntax and are designed to work in Mermaid Live Editor.

## Important usage note

Mermaid Live Editor accepts **raw Mermaid source**, not an entire Markdown document. Use either method:

1. Open a file from `design-docs/mermaid/` and paste its complete contents into Mermaid Live Editor.
2. Copy only the text **inside** one `mermaid` code block below. Do not copy the Markdown heading or the opening and closing backticks.

## 1. Azure runtime architecture

Source file: `design-docs/mermaid/01-azure-runtime-architecture.mmd`

```mermaid
flowchart LR
    User[Customer or Agent Browser]
    Frontend[Serviqora Web on Azure Container Apps]
    Backend[Serviqora FastAPI on Azure Container Apps]
    Database[(Azure Database for PostgreSQL Flexible Server)]
    Vault[Azure Key Vault]
    Storage[Azure Blob Storage]
    Monitor[Application Insights and Log Analytics]
    Registry[Azure Container Registry]

    User -->|HTTPS| Frontend
    Frontend -->|Internal HTTPS API calls| Backend
    Backend -->|Private TCP 5432| Database
    Backend -->|Managed identity| Vault
    Backend -->|Managed identity| Storage
    Frontend -. pulls image .-> Registry
    Backend -. pulls image .-> Registry
    Frontend --> Monitor
    Backend --> Monitor
```

## 2. Request submission sequence

Source file: `design-docs/mermaid/02-request-submission-sequence.mmd`

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant Web as Serviqora Web
    participant API as Serviqora API
    participant DB as PostgreSQL

    Customer->>Web: Select a service and request type
    Web->>API: POST /api/v1/requests
    API->>DB: Validate organization membership
    API->>DB: Validate request type
    API->>DB: Lock service project counter
    API->>DB: Insert request and audit event
    DB-->>API: Commit transaction
    API-->>Web: Return HTTP 201 and request key
    Web-->>Customer: Display request details
```

## 3. Refresh-token rotation

Source file: `design-docs/mermaid/03-refresh-token-rotation.mmd`

```mermaid
sequenceDiagram
    autonumber
    actor Browser
    participant API as Serviqora API
    participant DB as PostgreSQL

    Browser->>API: POST /api/v1/auth/refresh
    Note over Browser,API: HttpOnly refresh cookie is included
    API->>DB: Find and lock hashed refresh session
    API->>DB: Revoke previous refresh session
    API->>DB: Create replacement refresh session
    DB-->>API: Commit transaction
    API-->>Browser: Return access token and new refresh cookie
```

## 4. Core data model

Source file: `design-docs/mermaid/04-core-data-model.mmd`

```mermaid
erDiagram
    USERS ||--o{ ORGANIZATION_MEMBERSHIPS : has
    ORGANIZATIONS ||--o{ ORGANIZATION_MEMBERSHIPS : contains
    ORGANIZATIONS ||--o{ SERVICE_PROJECTS : owns
    SERVICE_PROJECTS ||--o{ REQUEST_TYPES : exposes
    SERVICE_PROJECTS ||--o{ SERVICE_REQUESTS : receives
    REQUEST_TYPES ||--o{ SERVICE_REQUESTS : classifies
    USERS ||--o{ SERVICE_REQUESTS : reports
    USERS ||--o{ SERVICE_REQUESTS : handles
    SERVICE_REQUESTS ||--o{ REQUEST_COMMENTS : contains
    ORGANIZATIONS ||--o{ AUDIT_EVENTS : records
    USERS ||--o{ REFRESH_SESSIONS : owns
```

## 5. Request lifecycle

Source file: `design-docs/mermaid/05-request-lifecycle.mmd`

```mermaid
stateDiagram-v2
    [*] --> OPEN
    OPEN --> TRIAGED: Agent triages
    TRIAGED --> IN_PROGRESS: Agent starts work
    IN_PROGRESS --> WAITING_FOR_CUSTOMER: More information required
    WAITING_FOR_CUSTOMER --> IN_PROGRESS: Customer responds
    IN_PROGRESS --> RESOLVED: Resolution supplied
    RESOLVED --> CLOSED: Customer accepts or timeout expires
    RESOLVED --> IN_PROGRESS: Customer reopens
    CLOSED --> [*]
```

## 6. Azure deployment flow

Source file: `design-docs/mermaid/06-azure-deployment-flow.mmd`

```mermaid
flowchart TD
    Developer[Developer or CI pipeline]
    Bicep[Azure Bicep templates]
    Platform[Deploy Azure platform resources]
    Build[Build frontend and backend containers]
    ACR[Push images to Azure Container Registry]
    Workload[Deploy Container Apps and migration job]
    Migrate[Run Alembic migration job]
    Verify[Verify health endpoints]

    Developer --> Bicep
    Bicep --> Platform
    Platform --> Build
    Build --> ACR
    ACR --> Workload
    Workload --> Migrate
    Migrate --> Verify
```
