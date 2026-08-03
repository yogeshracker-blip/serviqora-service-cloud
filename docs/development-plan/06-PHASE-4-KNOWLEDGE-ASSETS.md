# Phase 4 - Serviqora Knowledge and Serviqora Assets

## 1. Objective

Add governed operational knowledge and a controlled asset/configuration foundation. Knowledge should reduce request volume and improve resolution. Assets should provide ownership, lifecycle, and relationship context for Requests, Incidents, Problems, and Changes.

## 2. Prerequisite gate

- Phase 3 work-item kernel and services exist.
- Comments, attachments, links, approvals, worker, notifications, and audit are stable.
- Cross-module authorization tests pass.

## 3. Implementation order

```text
4A.1 Knowledge spaces, categories, and article lifecycle
4A.2 Full-text search, feedback, and request deflection
4A.3 Knowledge integration with work items
4B.1 Asset schema and controlled object types
4B.2 Asset records, ownership, and lifecycle
4B.3 Relationships and impact context
4B.4 CSV imports and discovery connector interface
4B.5 Work-item/service links and reporting
```

Do not start semantic/vector search until Phase 6. Phase 4 uses reliable PostgreSQL full-text search and well-defined permissions.

## 4. Branches

```powershell
git switch main
git pull
git switch -c feat/phase-4-knowledge-foundation
```

Later:

```text
feat/phase-4-knowledge-search
feat/phase-4-assets-schema
feat/phase-4-assets-imports
feat/phase-4-assets-relationships
```

# Part A - Serviqora Knowledge

## 5. Knowledge architecture

```text
Knowledge Space
 -> Category hierarchy
 -> Article
 -> Immutable Article Versions
 -> Review/Approval
 -> Publication audience
 -> Search index
 -> Feedback and usage analytics
```

## 6. Data model

Create:

```text
backend/app/knowledge/models.py
backend/app/knowledge/schemas.py
backend/app/knowledge/service.py
backend/app/knowledge/policies.py
backend/app/knowledge/search.py
backend/app/knowledge/routes.py
```

Tables:

```text
knowledge_spaces
- id
- organization_id
- name
- slug
- description
- owner_team_id nullable
- default_visibility
- is_active

knowledge_categories
- id
- space_id
- parent_id nullable
- name
- slug
- display_order

knowledge_articles
- id
- organization_id
- space_id
- category_id nullable
- current_published_version_id nullable
- status
- owner_id
- review_due_at nullable
- archived_at nullable
- created_at
- updated_at

knowledge_article_versions
- id
- article_id
- version_number
- title
- summary
- body_source
- body_format
- rendered_body
- visibility
- change_note
- created_by_id
- created_at
- submitted_at nullable
- approved_by_id nullable
- approved_at nullable
- published_at nullable
- unique(article_id, version_number)

knowledge_article_permissions
knowledge_article_tags
knowledge_feedback
knowledge_usage_events
```

Recommended status:

```text
DRAFT -> IN_REVIEW -> APPROVED -> PUBLISHED -> REVIEW_DUE -> ARCHIVED
```

A rejected review creates a decision/comment and returns the version to Draft; it does not overwrite history.

## 7. Content security

Choose Markdown as the initial authoring format. Sanitize rendered HTML using a maintained allow-list library.

Rules:

- no arbitrary script/style/iframe
- attachment download uses existing secure attachment service
- external links use safe attributes
- customer audience never receives internal-only content
- permission filter applies before search ranking/snippets
- version history is immutable

## 8. Migration

```powershell
Set-Location backend
alembic revision --autogenerate -m "add knowledge management"
alembic upgrade head
```

Review indexes:

- organization/status
- space/category
- current published version
- review due date
- full-text search index later

## 9. API routes

### Customer/agent read

```text
GET /api/v1/knowledge/spaces
GET /api/v1/knowledge/categories
GET /api/v1/knowledge/articles
GET /api/v1/knowledge/articles/{id-or-slug}
GET /api/v1/knowledge/search?q=
POST /api/v1/knowledge/articles/{id}/feedback
```

### Author/admin lifecycle

```text
POST   /api/v1/knowledge/articles
POST   /api/v1/knowledge/articles/{id}/versions
PATCH  /api/v1/knowledge/article-versions/{version_id}
POST   /api/v1/knowledge/article-versions/{version_id}/submit
POST   /api/v1/knowledge/article-versions/{version_id}/approve
POST   /api/v1/knowledge/article-versions/{version_id}/reject
POST   /api/v1/knowledge/article-versions/{version_id}/publish
POST   /api/v1/knowledge/articles/{id}/archive
```

Use ETag/version checks to prevent two authors from silently overwriting a draft.

## 10. Frontend files

```text
frontend/src/pages/knowledge/KnowledgeHomePage.tsx
frontend/src/pages/knowledge/KnowledgeArticlePage.tsx
frontend/src/pages/knowledge/KnowledgeEditorPage.tsx
frontend/src/pages/knowledge/KnowledgeReviewQueuePage.tsx
frontend/src/pages/knowledge/KnowledgeAdminPage.tsx
frontend/src/features/knowledge/
```

Components:

- category tree
- search box and filters
- article viewer
- Markdown editor with preview
- version history
- reviewer decision panel
- visibility badge
- feedback widget
- review-due queue

## 11. GUI implementation/acceptance

### Author flow

1. Sign in as Agent/Knowledge Author.
2. Open **Knowledge > Create article**.
3. Select space and category.
4. Enter title, summary, and Markdown content.
5. Add tags.
6. Select audience: internal or customer-visible.
7. Save draft.
8. Preview rendered content.
9. Submit for review.

### Reviewer flow

1. Sign in as configured reviewer.
2. Open **Knowledge > Review queue**.
3. Compare content and change note.
4. Reject with comment or approve.
5. Publish approved version.

### Customer flow

1. Sign in as customer.
2. Search knowledge.
3. Confirm internal article is absent from both results and direct URL.
4. Open public article.
5. Submit helpful/not helpful feedback.

## 12. PostgreSQL full-text search

### 12.1 Add generated/search vector strategy

Use PostgreSQL `tsvector` over title, summary, body text, and tags. Weight title higher than body.

Migration can add:

- `search_vector` column or expression/index strategy
- GIN index

Choose a language configuration appropriate to initial content; document multilingual limitations.

### 12.2 Query pipeline

1. authorize search audience and spaces
2. build safe web-search query
3. filter published/current versions
4. rank
5. return sanitized snippets
6. log a privacy-safe search usage event

### 12.3 Tests

- internal article never enters customer result payload
- phrase and partial searches behave as documented
- dangerous query characters do not create SQL injection
- ranking is stable enough for acceptance dataset
- archived/review draft absent

## 13. Request deflection

Integrate published articles into `PortalPage` and dynamic request form flow.

Sequence:

```text
Customer enters summary
 -> debounced search request
 -> relevant public articles displayed
 -> customer opens article
 -> optionally marks issue solved
 -> submit remains available
```

Track:

- suggestion displayed
- article opened
- request abandoned after article
- request submitted after article

Do not claim true deflection solely because a request was not submitted; use a documented metric definition.

## 14. Link knowledge to work items

Add link operations:

```text
POST /api/v1/work-items/{id}/knowledge-links
GET  /api/v1/work-items/{id}/knowledge-links
```

Use cases:

- agent attaches resolution article
- known error links workaround article
- PIR links runbook
- change links implementation procedure

## 15. Knowledge review worker

Use the outbox/worker to:

- mark articles review due
- notify owner/reviewer
- expire temporary publications when configured
- rebuild search vector if asynchronous processing is chosen

Tests must freeze time and verify no duplicate notification.

# Part B - Serviqora Assets

## 16. Asset scope and guardrails

Do not begin with an unlimited user-defined CMDB that allows arbitrary executable schemas. Start with controlled, versioned object-type definitions.

Initial types:

- Server
- Virtual Machine
- Application
- Database
- Network Device
- User Device
- Cloud Resource
- Business Service

## 17. Asset model

Create:

```text
backend/app/assets/models.py
backend/app/assets/schemas.py
backend/app/assets/service.py
backend/app/assets/policies.py
backend/app/assets/imports.py
backend/app/assets/relationships.py
backend/app/assets/routes.py
```

Tables:

```text
asset_schemas
- id
- organization_id
- name
- description
- status

asset_types
- id
- schema_id
- name
- key
- icon
- version
- is_active

asset_attribute_definitions
- id
- asset_type_id
- key
- label
- data_type
- required
- unique_within_type
- searchable
- configuration JSON
- display_order

assets
- id
- organization_id
- asset_type_id
- asset_key
- display_name
- status
- owner_user_id nullable
- owner_team_id nullable
- lifecycle_state
- source
- source_external_id nullable
- last_seen_at nullable
- created_at
- updated_at
- retired_at nullable

asset_attribute_values
- asset_id
- attribute_definition_id
- value_json
- normalized_text/number/date columns as needed

asset_relationship_types
asset_relationships
asset_history
```

Use explicit typed storage or validated JSON plus normalized searchable columns. Do not allow an asset to reference an object in another organization.

## 18. Lifecycle model

Initial states:

```text
PLANNED -> ORDERED -> IN_STOCK -> IN_USE -> MAINTENANCE -> RETIRED -> DISPOSED
```

Not every type uses every state. Define allowed transitions per type/lifecycle policy.

## 19. Asset APIs

```text
GET/POST/PATCH asset schemas
GET/POST/PATCH asset types
GET/POST/PATCH attribute definitions
GET/POST/PATCH assets
POST asset lifecycle transition
GET asset history
POST/DELETE asset relationships
GET relationship graph
```

List/search API must support:

- type
- lifecycle state
- owner
- source
- last seen range
- attribute filters through allow-listed operators

## 20. Frontend assets experience

```text
frontend/src/pages/assets/AssetSearchPage.tsx
frontend/src/pages/assets/AssetDetailPage.tsx
frontend/src/pages/assets/AssetTypeAdminPage.tsx
frontend/src/pages/assets/AssetImportPage.tsx
frontend/src/pages/assets/AssetGraphPage.tsx
frontend/src/features/assets/
```

### GUI acceptance

1. Admin opens **Assets > Object types**.
2. Creates or uses Server type.
3. Defines hostname, environment, operating system, IP, and support group.
4. Publishes type version.
5. Creates an asset manually.
6. Assigns owner/team.
7. Moves lifecycle state.
8. Creates relationship Application `RUNS_ON` Server.
9. Opens graph and inspects neighbors.
10. Links asset to Incident and Change.

## 21. Asset authorization

Separate permissions:

- schema administration
- asset create/update
- lifecycle transition
- relationship management
- import
- sensitive attribute view
- work-item link

Certain attributes such as serial number, user assignment, network address, or cloud identifiers may need field-level access and redaction.

## 22. CSV import

### 22.1 Import tables

```text
asset_import_jobs
asset_import_rows
asset_import_mappings
asset_import_errors
```

### 22.2 Workflow

1. User uploads CSV through attachment/storage service.
2. Selects asset type.
3. Maps columns to attributes.
4. Chooses create/update matching key.
5. Runs validation preview.
6. Fixes mapping/errors.
7. Starts import worker job.
8. Worker processes bounded batches.
9. UI displays created, updated, skipped, failed counts.
10. Audit and history capture source.

### 22.3 PowerShell test data

Create a safe sample:

```powershell
@"
hostname,environment,operating_system,owner_email
srv-dev-001,Development,Windows Server 2022,agent@example.test
srv-dev-002,Development,Ubuntu 24.04,agent@example.test
"@ | Set-Content reports\sample-assets.csv
```

Do not use real infrastructure inventory in a public demo repository.

### 22.4 Tests

- CSV formula injection neutralized in exports/previews
- duplicate matching deterministic
- cross-tenant owner email not resolved
- partial failures reported
- retry does not duplicate assets
- import file retention policy

## 23. Discovery connector interface

Phase 4 creates the interface, not every connector.

```text
AssetDiscoveryConnector
- test_connection
- discover_types
- fetch_page(cursor)
- normalize(record)
- identity_key(record)
```

Potential later connectors:

- Azure Resource Graph
- AWS Resource APIs
- VMware vCenter
- Microsoft Intune
- Active Directory/Entra inventory

Connector secrets use Key Vault references and the Phase 5 connector framework.

## 24. Relationship and impact rules

Relationship examples:

```text
Application DEPENDS_ON Database
Application RUNS_ON Server
BusinessService USES Application
VirtualMachine HOSTED_ON Hypervisor
UserDevice ASSIGNED_TO User
```

Rules:

- relationship type defines allowed source/target types
- duplicate active relationship prevented
- self-link blocked unless explicitly valid
- deletion/retirement preserves history
- graph traversal has depth/node limits

Impact preview for Change:

1. load directly selected assets/services
2. traverse allowed impact relationships to bounded depth
3. apply tenant scope
4. show explanation path
5. do not automatically change risk without versioned rules

## 25. Link Assets with ITSM records

Create shared links:

```text
work_item_assets
- work_item_id
- asset_id
- relationship_role (AFFECTED, CAUSING, CHANGED, REQUESTED_FOR)
```

Frontend work-item detail adds Assets panel.

Test:

- request customer sees only customer-safe asset summary
- agent sees permitted attributes
- change conflict uses affected assets
- incident impact shows service/asset relationships

## 26. Reporting

Knowledge:

- searches with no results
- article views
- helpful rate
- review overdue
- reuse by agents
- deflection proxy metrics

Assets:

- lifecycle counts
- unowned assets
- stale last-seen assets
- expiring warranty/support
- assets by source
- high-criticality assets with open incidents/changes

## 27. Local validation

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
alembic upgrade head
pytest --cov=app --cov-report=term-missing
ruff check app tests
mypy app

Set-Location ..\frontend
npm ci
npm run test
npm run lint
npm run build

Set-Location ..
podman compose up --build -d
podman compose logs --tail 200 worker
```

## 28. Azure validation

No new compute platform is required. Verify:

- Blob container supports article/asset import attachments
- worker handles review/import jobs
- PostgreSQL storage and indexes remain healthy
- Application Insights shows search/import performance
- Key Vault stores connector configuration only when required

Azure portal:

1. PostgreSQL > **Query Performance Insight** or available performance views.
2. Application Insights > **Performance**, filter knowledge/assets routes.
3. Container Apps > worker logs, inspect import job correlation IDs.
4. Storage account > containers, verify private imports and retention.

## 29. Playwright scenarios

```text
knowledge-author-review-publish.spec.ts
knowledge-customer-permissions.spec.ts
knowledge-deflection.spec.ts
asset-schema-lifecycle.spec.ts
asset-import.spec.ts
asset-relationship-impact.spec.ts
work-item-asset-link.spec.ts
```

## 30. Common failures

### Customer can open article by direct URL

List filtering is not enough. Article detail must run the same publication and audience policy.

### Search result leaks internal snippet

Apply permission filter before ranking/snippet generation. Do not fetch all matches and remove them after snippet creation.

### Asset schema edit breaks old assets

Version type definitions. Create a new version and migration mapping rather than mutating the meaning of a published attribute.

### Import consumes excessive memory

Stream file, validate in chunks, process bounded batches, and store row errors without loading the entire file.

### Relationship graph hangs

Enforce depth, node, edge, and time limits; detect cycles; paginate large neighbor lists.

## 31. Rollback

- Knowledge publication rollback: repoint current published version to prior approved version; preserve history.
- Asset schema rollback: reactivate prior type version; run a compensating mapping only after validation.
- Import rollback: identify all records changed by import job; provide preview and controlled compensating action rather than deleting unrelated updates.
- Search rollback: disable new index/query path while retaining article data.

## 32. Definition of done

- [ ] Knowledge spaces/categories exist.
- [ ] Draft-review-approve-publish-version lifecycle works.
- [ ] Sanitization and audience permissions are tested.
- [ ] PostgreSQL full-text search is tenant and audience safe.
- [ ] Request portal suggestions and usage metrics work.
- [ ] Assets use controlled versioned types and attributes.
- [ ] Ownership and lifecycle work.
- [ ] Relationships are validated and bounded.
- [ ] CSV import is previewable, idempotent, and auditable.
- [ ] Discovery connector interface exists without false connector claims.
- [ ] ITSM records link to knowledge/assets safely.
- [ ] Reports and E2E tests pass.
- [ ] Azure worker/storage/database telemetry is healthy.

## 33. Copilot/Claude execution prompt

```text
Implement either Serviqora Knowledge or Serviqora Assets as the bounded Phase 4 subphase selected for this branch. Start in Plan mode and inspect the existing tenant, permission, search, attachment, request, incident, change, audit, and storage abstractions. For Knowledge, preserve immutable article versions and publication permissions. For Assets, begin with governed schemas and controlled types rather than an unlimited CMDB. Define models, migration, APIs, UI, search/indexing, import or publication jobs, authorization, audit, tests, telemetry, rollback, and manual GUI validation. Add cross-tenant tests and do not expose unpublished knowledge or unauthorized asset relationships.
```

