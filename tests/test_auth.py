from tests.helpers import get_auth_header


def test_register_success(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "New Volunteer",
            "email": "new@test.com",
            "password": "password123",
            "role": "VOLUNTEER",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["data"]["full_name"] == "New Volunteer"
    assert data["data"]["email"] == "new@test.com"
    assert data["data"]["role"] == "VOLUNTEER"


def test_register_as_admin(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "New Admin",
            "email": "newadmin@test.com",
            "password": "password123",
            "role": "ADMIN",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["data"]["full_name"] == "New Admin"
    assert data["data"]["role"] == "ADMIN"
    assert "Admin registered successfully" in data["message"]


def test_register_duplicate_email(client, volunteer_user):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Duplicate User",
            "email": "volunteer@test.com",
            "password": "password123",
        },
    )
    assert response.status_code == 409
    data = response.json()
    assert data["success"] is False


def test_login_success(client, volunteer_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "volunteer@test.com", "password": "password123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert data["data"]["role"] == "VOLUNTEER"
    assert data["data"]["email"] == "volunteer@test.com"


def test_admin_login_returns_role(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.com", "password": "password123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["role"] == "ADMIN"
    assert "Admin login successful" in data["message"]


def test_login_bad_password(client, volunteer_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "volunteer@test.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    data = response.json()
    assert data["success"] is False


def test_auth_me(client, volunteer_user):
    headers = get_auth_header(client, "volunteer@test.com", "password123")
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["email"] == "volunteer@test.com"


def test_auth_me_unauthorized(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
