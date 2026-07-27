import os
from collections.abc import AsyncGenerator

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./unused-test.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key-that-is-long-enough-for-serviqora")

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.db.session import Base, get_db
from app.main import app


class AsyncSessionAdapter:
    def __init__(self, session: Session):
        self.sync_session = session

    def add(self, instance):
        self.sync_session.add(instance)

    def add_all(self, instances):
        self.sync_session.add_all(instances)

    async def scalar(self, statement):
        return self.sync_session.scalar(statement)

    async def scalars(self, statement):
        return self.sync_session.scalars(statement)

    async def execute(self, statement):
        return self.sync_session.execute(statement)

    async def get(self, entity, ident):
        return self.sync_session.get(entity, ident)

    async def flush(self):
        self.sync_session.flush()

    async def commit(self):
        self.sync_session.commit()

    async def rollback(self):
        self.sync_session.rollback()

    async def refresh(self, instance):
        self.sync_session.refresh(instance)


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base.metadata.create_all(engine)


@pytest_asyncio.fixture
async def db() -> AsyncGenerator[AsyncSessionAdapter, None]:
    session = SessionLocal()
    try:
        yield AsyncSessionAdapter(session)
    finally:
        session.rollback()
        session.close()
        with engine.begin() as connection:
            for table in reversed(Base.metadata.sorted_tables):
                connection.execute(table.delete())


@pytest_asyncio.fixture
async def client(db: AsyncSessionAdapter) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def session_data(client: AsyncClient) -> dict:
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Serviqora Owner",
            "email": "owner@example.com",
            "password": "StrongPass123",
            "company_name": "Example Operations",
            "job_title": "Service Operations Lead",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


@pytest_asyncio.fixture
async def auth_headers(session_data: dict) -> dict[str, str]:
    return {"Authorization": f"Bearer {session_data['access_token']}"}


@pytest_asyncio.fixture
async def service_project(client: AsyncClient, auth_headers: dict, session_data: dict) -> dict:
    organization_id = session_data["memberships"][0]["organization"]["id"]
    response = await client.post(
        "/api/v1/service-projects",
        headers=auth_headers,
        json={
            "organization_id": organization_id,
            "name": "IT Help Center",
            "key": "ITH",
            "description": "Enterprise IT support portal",
            "template": "IT_SERVICE",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()
