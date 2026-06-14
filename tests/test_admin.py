from tests.helpers import create_event, get_auth_header


def test_admin_dashboard(client, admin_user, volunteer_profile):
    headers = get_auth_header(client, "admin@test.com", "password123")
    response = client.get("/api/v1/admin/dashboard", headers=headers)
    assert response.status_code == 200
    data = response.json()["data"]
    assert "total_volunteers" in data
    assert "total_events" in data
    assert data["total_volunteers"] >= 1


def test_admin_list_volunteers(client, admin_user, volunteer_profile):
    headers = get_auth_header(client, "admin@test.com", "password123")
    response = client.get("/api/v1/admin/volunteers", headers=headers)
    assert response.status_code == 200
    assert len(response.json()["data"]) >= 1


def test_admin_list_events(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "password123")
    create_event(client, headers)
    response = client.get("/api/v1/admin/events", headers=headers)
    assert response.status_code == 200
    assert len(response.json()["data"]) >= 1


def test_volunteer_cannot_access_admin_dashboard(client, volunteer_user):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.get("/api/v1/admin/dashboard", headers=headers)
    assert response.status_code == 403
