import pytest


@pytest.mark.asyncio
async def test_registration_creates_owner_workspace(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Yogesh Bhandari",
            "email": "yogesh@example.com",
            "password": "CloudPass123",
            "company_name": "Serviqora Labs",
        },
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload["user"]["email"] == "yogesh@example.com"
    assert payload["memberships"][0]["role"] == "OWNER"
    assert payload["memberships"][0]["organization"]["slug"] == "serviqora-labs"
    assert "serviqora_refresh_token" in client.cookies


@pytest.mark.asyncio
async def test_duplicate_email_is_rejected(client, session_data):
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Duplicate User",
            "email": "owner@example.com",
            "password": "StrongPass123",
            "company_name": "Another Company",
        },
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_refresh_rotation_revokes_previous_token(client, session_data):
    old_token = client.cookies.get("serviqora_refresh_token")
    response = await client.post("/api/v1/auth/refresh")
    assert response.status_code == 200
    new_token = client.cookies.get("serviqora_refresh_token")
    assert new_token and new_token != old_token

    client.cookies.clear()
    client.cookies.set(
        "serviqora_refresh_token",
        old_token,
        path="/api/v1/auth",
    )
    replay = await client.post("/api/v1/auth/refresh")
    assert replay.status_code == 401

    # Reuse detection invalidates the active replacement session as a precaution.
    client.cookies.clear()
    client.cookies.set(
        "serviqora_refresh_token",
        new_token,
        path="/api/v1/auth",
    )
    replacement_replay = await client.post("/api/v1/auth/refresh")
    assert replacement_replay.status_code == 401


@pytest.mark.asyncio
async def test_login_rejects_wrong_password(client, session_data):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "owner@example.com", "password": "WrongPassword9"},
    )
    assert response.status_code == 401
