# Docker Compose Reference

This document explains the local Docker Compose setup for Serviqora Service Cloud, including the expected images, containers, health checks, and why Kubernetes pods are not created by the local Compose environment.

## Local Compose services

The repository uses `docker-compose.yml` to run the local development environment. It defines three application services:

- `postgres` — PostgreSQL database service using `postgres:17-alpine`.
- `backend` — Python FastAPI backend service built from `backend/Dockerfile`.
- `frontend` — React frontend service built from `frontend/Dockerfile` and served by Nginx.

### Expected runtime containers

For a successful local startup, Docker Compose should create these three application containers:

- `serviqora-service-cloud_backend_1`
- `serviqora-service-cloud_frontend_1`
- `serviqora-service-cloud_postgres_1`

Depending on the Docker Compose implementation and UI, the service names may appear with a project prefix and separator, but the important fact is that there are three runtime application containers.

## Expected images

The important runtime images for this repository are:

| Image | Purpose |
|---|---|
| `serviqora-service-cloud-frontend` | React application built into `dist` and served through Nginx |
| `serviqora-service-cloud-backend` | Python FastAPI application |
| `postgres:17-alpine` | PostgreSQL database |

### Build-time helper image

The Compose build process may also use a BuildKit helper image such as:

- `moby/buildkit:buildx-stable-1`

This image is used by Docker BuildKit to build container images. It is not part of the Serviqora runtime application.

### Cached base images

You may also see cached base images while building or in your local image cache, for example:

- `node:22-alpine`
- `nginx:1.27-alpine`
- `python:3.12-slim`

These are used while building the frontend and backend images and are normal to see in Docker Desktop or the local image cache.

## Health check behavior

The backend service includes a health check in `docker-compose.yml`:

```yaml
healthcheck:
  test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]
  interval: 10s
  timeout: 5s
  retries: 10
```

This means Docker periodically calls:

- `http://localhost:8000/health`

A repeated `200 OK` status from that endpoint means:

- The backend process is running
- FastAPI is responding
- The health endpoint is reachable
- Docker considers the backend healthy

This is expected behavior and is not an infinite loop or application failure.

## Container counts and expectations

For the local Docker Compose architecture, the expected resources are:

- Application containers: 3
  - frontend
  - backend
  - postgres
- Optional BuildKit helper container: 1
  - May appear as `buildx_buildkit_default` or similar
- Compose network: 1
- PostgreSQL data volume: 1

### Normal visible totals

Docker Desktop may show:

- 3 application containers
- 1 BuildKit helper container

That is normal for a build and run cycle.

## Why there are no pods locally

Local Docker Compose does not create Kubernetes pods. The current local setup uses Docker Compose and containers only.

The current Azure production design uses Azure Container Apps, not AKS. Azure Container Apps manages container replicas for you, but it does not expose Kubernetes pod objects in the same way as AKS.

## Service relationships

The local network created by Docker Compose allows:

- Frontend container to call backend on `http://backend:8000`
- Backend container to call PostgreSQL on `postgres:5432`

The `frontend` service is exposed on host port `8080`, and the `backend` service is exposed on host port `8000`.

## Important cleanup note

Do not remove the PostgreSQL data volume unless you intentionally want to delete local database state.

```bash
docker compose down -v
```

The `-v` option removes the `postgres_data` volume defined by `docker-compose.yml`.
