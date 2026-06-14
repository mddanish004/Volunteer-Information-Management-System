from tests.helpers import create_event, get_auth_header


def test_analytics_overview(client, admin_user, volunteer_profile):
    headers = get_auth_header(client, "admin@test.com", "password123")
    create_event(client, headers)
    response = client.get("/api/v1/analytics/overview", headers=headers)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["total_volunteers"] >= 1
    assert data["total_events"] >= 1
    assert "completed_events" in data
    assert "total_registrations" in data


def test_volunteer_cannot_access_analytics(client, volunteer_user):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.get("/api/v1/analytics/overview", headers=headers)
    assert response.status_code == 403
