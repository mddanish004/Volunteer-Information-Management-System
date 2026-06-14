from tests.helpers import create_volunteer_profile, get_auth_header, volunteer_payload


def test_create_volunteer_profile(client, volunteer_user):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.post(
        "/api/v1/volunteers",
        headers=headers,
        json=volunteer_payload(),
    )
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["data"]["full_name"] == "Test Volunteer"
    assert data["data"]["city"] == "Mumbai"


def test_duplicate_volunteer_profile(client, volunteer_user, volunteer_profile):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.post(
        "/api/v1/volunteers",
        headers=headers,
        json=volunteer_payload(),
    )
    assert response.status_code == 409
    assert response.json()["success"] is False


def test_get_my_profile(client, volunteer_user, volunteer_profile):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.get("/api/v1/volunteers/profile/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["id"] == str(volunteer_profile.id)


def test_admin_list_volunteers(client, admin_user, volunteer_profile):
    headers = get_auth_header(client, "admin@test.com", "password123")
    response = client.get("/api/v1/volunteers", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert len(data["data"]) >= 1


def test_volunteer_cannot_list_all(client, volunteer_user):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.get("/api/v1/volunteers", headers=headers)
    assert response.status_code == 403


def test_get_volunteer_by_id(client, volunteer_user, volunteer_profile):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.get(
        f"/api/v1/volunteers/{volunteer_profile.id}",
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["data"]["id"] == str(volunteer_profile.id)


def test_update_own_profile(client, volunteer_user, volunteer_profile):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.put(
        f"/api/v1/volunteers/{volunteer_profile.id}",
        headers=headers,
        json={"city": "Pune"},
    )
    assert response.status_code == 200
    assert response.json()["data"]["city"] == "Pune"


def test_admin_delete_volunteer(client, admin_user, volunteer_user, volunteer_profile):
    headers = get_auth_header(client, "admin@test.com", "password123")
    response = client.delete(
        f"/api/v1/volunteers/{volunteer_profile.id}",
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["success"] is True
