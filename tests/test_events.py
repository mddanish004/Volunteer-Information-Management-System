from tests.helpers import create_event, event_payload, get_auth_header


def test_admin_creates_event(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "password123")
    response = create_event(client, headers)
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["data"]["title"] == "Food Distribution Drive"


def test_volunteer_cannot_create_event(client, volunteer_user):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = create_event(client, headers, title="Unauthorized Event")
    assert response.status_code == 403
    assert response.json()["success"] is False


def test_list_events(client, admin_user, volunteer_user):
    admin_headers = get_auth_header(client, "admin@test.com", "password123")
    create_event(client, admin_headers)
    volunteer_headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.get("/api/v1/events", headers=volunteer_headers)
    assert response.status_code == 200
    assert len(response.json()["data"]) >= 1


def test_get_event_by_id(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "password123")
    created = create_event(client, headers).json()["data"]
    response = client.get(f"/api/v1/events/{created['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json()["data"]["id"] == created["id"]


def test_update_event(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "password123")
    created = create_event(client, headers).json()["data"]
    response = client.put(
        f"/api/v1/events/{created['id']}",
        headers=headers,
        json={"title": "Updated Event Title"},
    )
    assert response.status_code == 200
    assert response.json()["data"]["title"] == "Updated Event Title"


def test_delete_event(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "password123")
    created = create_event(client, headers).json()["data"]
    response = client.delete(f"/api/v1/events/{created['id']}", headers=headers)
    assert response.status_code == 200
    get_response = client.get(f"/api/v1/events/{created['id']}", headers=headers)
    assert get_response.status_code == 404


def test_get_event_participants(client, admin_user, volunteer_user, volunteer_profile):
    admin_headers = get_auth_header(client, "admin@test.com", "password123")
    event_id = create_event(client, admin_headers).json()["data"]["id"]
    volunteer_headers = get_auth_header(client, "volunteer@test.com", "password123")
    client.post(f"/api/v1/events/{event_id}/register", headers=volunteer_headers)
    response = client.get(
        f"/api/v1/events/{event_id}/participants",
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert len(response.json()["data"]) == 1
