from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.telemetry import configure_telemetry

configure_telemetry()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "Serviqora Service Cloud - Service operations, intelligently unified. "
        "Multi-tenant service management API foundation."
    ),
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health", tags=["Platform"])
async def health() -> dict[str, str]:
    return {
        "status": "healthy",
        "service": "serviqora-service-cloud-api",
        "version": settings.VERSION,
    }


@app.get("/", tags=["Platform"])
async def root() -> dict[str, str]:
    return {
        "name": "Serviqora Service Cloud",
        "tagline": "Service operations, intelligently unified.",
        "docs": "/docs",
    }
