import pytest


@pytest.mark.asyncio
async def test_owner_can_add_existing_user_as_agent(client, auth_headers, session_data):
    second = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Service Agent",
            "email": "agent@example.com",
            "password": "AgentPass123",
            "company_name": "Agent Personal Workspace",
        },
    )
    assert second.status_code == 201
    organization_id = session_data["memberships"][0]["organization"]["id"]

    added = await client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=auth_headers,
        json={"email": "agent@example.com", "role": "AGENT"},
    )
    assert added.status_code == 201, added.text
    assert added.json()["role"] == "AGENT"
    assert added.json()["user"]["email"] == "agent@example.com"

    members = await client.get(
        f"/api/v1/organizations/{organization_id}/members", headers=auth_headers
    )
    assert members.status_code == 200
    assert {item["user"]["email"] for item in members.json()} == {
        "owner@example.com",
        "agent@example.com",
    }
