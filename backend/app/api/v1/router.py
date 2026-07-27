from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    dashboard,
    modules,
    organizations,
    requests,
    service_projects,
    users,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(organizations.router)
api_router.include_router(dashboard.router)
api_router.include_router(service_projects.router)
api_router.include_router(requests.router)
api_router.include_router(modules.router)
