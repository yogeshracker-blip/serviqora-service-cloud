# Serviqora revision 2.1 report

## Requested corrections

### 1. Mermaid diagrams

`design-docs/05-PHASE1-MERMAID-DIAGRAMS.md` was recreated with six diagrams using conservative Mermaid syntax.

Mermaid Live accepts raw Mermaid source rather than an entire Markdown document. Directly import or paste one of these files:

- `design-docs/mermaid/01-azure-runtime-architecture.mmd`
- `design-docs/mermaid/02-request-submission-sequence.mmd`
- `design-docs/mermaid/03-refresh-token-rotation.mmd`
- `design-docs/mermaid/04-core-data-model.mmd`
- `design-docs/mermaid/05-request-lifecycle.mmd`
- `design-docs/mermaid/06-azure-deployment-flow.mmd`

The Markdown blocks and raw files are synchronized by validation.

### 2. Infrastructure

The infrastructure directory now contains a working Azure baseline:

```text
infrastructure/
├── README.md
└── azure/
    ├── README.md
    ├── bootstrap.bicep
    ├── workload.bicep
    ├── parameters/
    │   ├── dev.bicepparam
    │   └── prod.bicepparam
    └── scripts/
        ├── deploy.sh
        └── deploy.ps1
```

The platform stage provisions networking, Azure Container Registry, Azure Database for PostgreSQL Flexible Server, Key Vault, managed identity, Blob Storage, Log Analytics, Application Insights, and an Azure Container Apps environment. The workload stage deploys the frontend, backend, and database-migration job.

### 3. Technology and service inventory

`docs/TECHNOLOGY-STACK.md` now identifies every principal language, framework, runtime, database, tool, and Azure service. It also distinguishes:

- implemented components;
- deployment foundations;
- future product services;
- SQL as a language versus PostgreSQL as the database system;
- Node.js as the frontend build runtime versus Nginx as the production static-file server.

### 4. Azure versus AWS

This repository is now explicitly **Azure-first**. No AWS service is required by the supplied production deployment path.

The recommended initial Azure compute target is Azure Container Apps, not AKS. The Kubernetes manifests remain portable reference material for a possible future AKS deployment when direct Kubernetes control is justified.

## Validation performed

- 14 backend API tests passed.
- Python compilation passed.
- Application import and OpenAPI generation passed.
- Six raw Mermaid sources passed structural checks and exactly match the six Markdown Mermaid blocks.
- Docker Compose, Kubernetes, and GitHub Actions YAML parsed successfully.
- The Bash Azure deployment script passed `bash -n` syntax validation.
- The project contains CI steps to render every raw Mermaid source with Mermaid CLI.
- The project contains CI steps to compile both Bicep templates on an Azure-enabled GitHub runner.

## Validation boundary

The execution environment did not include Azure CLI/Bicep and could not reach the npm or GitHub package registries. Therefore, local Bicep compilation and a complete frontend `npm ci`, lint, and production build were not claimed. The repository CI workflow performs Bicep compilation, while a network-enabled workstation or CI runner should perform the frontend dependency and build checks before deployment.
