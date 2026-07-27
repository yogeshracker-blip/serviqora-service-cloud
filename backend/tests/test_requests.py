import pytest


async def create_request(client, auth_headers, project, summary="Email service unavailable"):
    types_response = await client.get(
        f"/api/v1/service-projects/{project['id']}/request-types",
        headers=auth_headers,
    )
    request_type = next(
        item for item in types_response.json() if item["name"] == "Report an incident"
    )
    return await client.post(
        "/api/v1/requests",
        headers=auth_headers,
        json={
            "service_project_id": project["id"],
            "request_type_id": request_type["id"],
            "summary": summary,
            "description": "Multiple employees cannot access email.",
            "priority": "HIGH",
        },
    )


@pytest.mark.asyncio
async def test_request_flow_and_numbering(client, auth_headers, service_project):
    first = await create_request(client, auth_headers, service_project)
    second = await create_request(client, auth_headers, service_project, "VPN access failure")
    assert first.status_code == 201, first.text
    assert second.status_code == 201, second.text
    assert first.json()["key"] == "ITH-1"
    assert second.json()["key"] == "ITH-2"

    transitioned = await client.post(
        f"/api/v1/requests/{first.json()['id']}/transitions",
        headers=auth_headers,
        json={"status": "IN_PROGRESS"},
    )
    assert transitioned.status_code == 200
    assert transitioned.json()["status"] == "IN_PROGRESS"


@pytest.mark.asyncio
async def test_comments_internal_notes_and_audit(client, auth_headers, service_project):
    created = await create_request(client, auth_headers, service_project)
    request_id = created.json()["id"]

    comment = await client.post(
        f"/api/v1/requests/{request_id}/comments",
        headers=auth_headers,
        json={"body": "Investigation has started.", "is_internal": False},
    )
    note = await client.post(
        f"/api/v1/requests/{request_id}/comments",
        headers=auth_headers,
        json={"body": "Check identity provider logs.", "is_internal": True},
    )
    assert comment.status_code == 201
    assert note.status_code == 201

    detail = await client.get(f"/api/v1/requests/{request_id}", headers=auth_headers)
    assert len(detail.json()["comments"]) == 2

    audit = await client.get(f"/api/v1/requests/{request_id}/audit", headers=auth_headers)
    actions = {event["action"] for event in audit.json()}
    assert "request.created" in actions
    assert "request.comment_added" in actions
    assert "request.internal_note_added" in actions


@pytest.mark.asyncio
async def test_invalid_transition_is_rejected(client, auth_headers, service_project):
    created = await create_request(client, auth_headers, service_project)
    response = await client.post(
        f"/api/v1/requests/{created.json()['id']}/transitions",
        headers=auth_headers,
        json={"status": "CLOSED"},
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_dashboard_summary(client, auth_headers, service_project):
    await create_request(client, auth_headers, service_project)
    response = await client.get("/api/v1/dashboard/summary", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["total_requests"] == 1
    assert response.json()["open_requests"] == 1
    assert response.json()["unassigned_requests"] == 1

@pytest.mark.asyncio
async def test_customer_cannot_see_internal_notes(
    client, db, auth_headers, session_data, service_project
):
    import uuid

    from app.core.security import hash_password
    from app.models.organization import OrganizationMembership, OrganizationRole
    from app.models.user import User

    customer = User(
        full_name="Portal Customer",
        email="customer@example.com",
        password_hash=hash_password("CustomerPass123"),
    )
    db.add(customer)
    await db.flush()
    db.add(
        OrganizationMembership(
            organization_id=uuid.UUID(session_data["memberships"][0]["organization"]["id"]),
            user_id=customer.id,
            role=OrganizationRole.CUSTOMER,
        )
    )
    await db.commit()

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "customer@example.com", "password": "CustomerPass123"},
    )
    customer_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    types_response = await client.get(
        f"/api/v1/service-projects/{service_project['id']}/request-types",
        headers=customer_headers,
    )
    created = await client.post(
        "/api/v1/requests",
        headers=customer_headers,
        json={
            "service_project_id": service_project["id"],
            "request_type_id": types_response.json()[0]["id"],
            "summary": "Customer-owned request",
            "priority": "MEDIUM",
        },
    )
    request_id = created.json()["id"]

    await client.post(
        f"/api/v1/requests/{request_id}/comments",
        headers=auth_headers,
        json={"body": "Private investigation details", "is_internal": True},
    )
    await client.post(
        f"/api/v1/requests/{request_id}/comments",
        headers=auth_headers,
        json={"body": "Public service update", "is_internal": False},
    )

    detail = await client.get(f"/api/v1/requests/{request_id}", headers=customer_headers)
    assert detail.status_code == 200
    assert [comment["body"] for comment in detail.json()["comments"]] == [
        "Public service update"
    ]
    assert detail.json()["first_response_at"] is not None
    assert detail.json()["due_at"] is not None

@pytest.mark.asyncio
async def test_request_update_rejects_null_required_fields(
    client, auth_headers, service_project
):
    created = await create_request(client, auth_headers, service_project)
    request_id = created.json()["id"]

    summary_response = await client.patch(
        f"/api/v1/requests/{request_id}",
        headers=auth_headers,
        json={"summary": None},
    )
    priority_response = await client.patch(
        f"/api/v1/requests/{request_id}",
        headers=auth_headers,
        json={"priority": None},
    )

    assert summary_response.status_code == 422
    assert priority_response.status_code == 422

