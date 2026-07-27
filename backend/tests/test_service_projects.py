import pytest


@pytest.mark.asyncio
async def test_create_project_provisions_default_request_types(
    client, auth_headers, session_data, service_project
):
    response = await client.get(
        f"/api/v1/service-projects/{service_project['id']}/request-types",
        headers=auth_headers,
    )
    assert response.status_code == 200
    names = {item["name"] for item in response.json()}
    assert names == {"Report an incident", "Request a service", "Ask a question"}


@pytest.mark.asyncio
async def test_project_key_is_unique_within_organization(
    client, auth_headers, session_data, service_project
):
    organization_id = session_data["memberships"][0]["organization"]["id"]
    response = await client.post(
        "/api/v1/service-projects",
        headers=auth_headers,
        json={
            "organization_id": organization_id,
            "name": "Duplicate Key",
            "key": "ITH",
            "template": "IT_SERVICE",
        },
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_list_projects_returns_accessible_projects(client, auth_headers, service_project):
    response = await client.get("/api/v1/service-projects", headers=auth_headers)
    assert response.status_code == 200
    assert [item["key"] for item in response.json()] == ["ITH"]
