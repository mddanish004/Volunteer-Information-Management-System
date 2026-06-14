from tests.helpers import create_event, get_auth_header


def test_admin_marks_attendance(client, admin_user, volunteer_user, volunteer_profile):
    admin_headers = get_auth_header(client, "admin@test.com", "password123")
    event_id = create_event(client, admin_headers).json()["data"]["id"]
    volunteer_headers = get_auth_header(client, "volunteer@test.com", "password123")
    client.post(f"/api/v1/events/{event_id}/register", headers=volunteer_headers)
    response = client.post(
        "/api/v1/attendance/mark",
        headers=admin_headers,
        json={
            "volunteer_id": str(volunteer_profile.id),
            "event_id": event_id,
            "status": "ATTENDED",
            "remarks": "On time",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["data"]["remarks"] == "On time"


def test_get_attendance_by_event(client, admin_user, volunteer_user, volunteer_profile):
    admin_headers = get_auth_header(client, "admin@test.com", "password123")
    event_id = create_event(client, admin_headers).json()["data"]["id"]
    volunteer_headers = get_auth_header(client, "volunteer@test.com", "password123")
    client.post(f"/api/v1/events/{event_id}/register", headers=volunteer_headers)
    client.post(
        "/api/v1/attendance/mark",
        headers=admin_headers,
        json={
            "volunteer_id": str(volunteer_profile.id),
            "event_id": event_id,
            "status": "ATTENDED",
        },
    )
    response = client.get(
        f"/api/v1/attendance/event/{event_id}",
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert len(response.json()["data"]) == 1


def test_get_attendance_by_volunteer(
    client, admin_user, volunteer_user, volunteer_profile
):
    admin_headers = get_auth_header(client, "admin@test.com", "password123")
    event_id = create_event(client, admin_headers).json()["data"]["id"]
    volunteer_headers = get_auth_header(client, "volunteer@test.com", "password123")
    client.post(f"/api/v1/events/{event_id}/register", headers=volunteer_headers)
    client.post(
        "/api/v1/attendance/mark",
        headers=admin_headers,
        json={
            "volunteer_id": str(volunteer_profile.id),
            "event_id": event_id,
            "status": "ATTENDED",
        },
    )
    response = client.get(
        f"/api/v1/attendance/volunteer/{volunteer_profile.id}",
        headers=volunteer_headers,
    )
    assert response.status_code == 200
    assert len(response.json()["data"]) == 1


def test_volunteer_cannot_mark_attendance(client, volunteer_user, volunteer_profile):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.post(
        "/api/v1/attendance/mark",
        headers=headers,
        json={
            "volunteer_id": str(volunteer_profile.id),
            "event_id": "00000000-0000-0000-0000-000000000001",
            "status": "ATTENDED",
        },
    )
    assert response.status_code == 403
