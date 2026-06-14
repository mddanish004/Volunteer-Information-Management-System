from tests.helpers import create_event, get_auth_header


def test_volunteer_registers_for_event(
    client, admin_user, volunteer_user, volunteer_profile
):
    admin_headers = get_auth_header(client, "admin@test.com", "password123")
    event_id = create_event(client, admin_headers).json()["data"]["id"]
    volunteer_headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.post(
        f"/api/v1/events/{event_id}/register",
        headers=volunteer_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["data"]["status"] == "REGISTERED"


def test_duplicate_registration_blocked(
    client, admin_user, volunteer_user, volunteer_profile
):
    admin_headers = get_auth_header(client, "admin@test.com", "password123")
    event_id = create_event(client, admin_headers).json()["data"]["id"]
    volunteer_headers = get_auth_header(client, "volunteer@test.com", "password123")
    client.post(f"/api/v1/events/{event_id}/register", headers=volunteer_headers)
    response = client.post(
        f"/api/v1/events/{event_id}/register",
        headers=volunteer_headers,
    )
    assert response.status_code == 409
    assert response.json()["success"] is False
