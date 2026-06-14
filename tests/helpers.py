from datetime import date, datetime, timedelta

from fastapi.testclient import TestClient

from app.models.user import User
from app.models.volunteer import Volunteer


def get_auth_header(client: TestClient, email: str, password: str) -> dict:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    token = response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def volunteer_payload() -> dict:
    return {
        "full_name": "Test Volunteer",
        "phone_number": "9876543210",
        "gender": "Male",
        "age": 22,
        "occupation": "Student",
        "college": "Test College",
        "city": "Mumbai",
        "state": "Maharashtra",
        "skills": "Teaching",
        "joining_date": date(2024, 1, 1).isoformat(),
        "emergency_contact": "9876543211",
        "blood_group": "O+",
    }


def event_payload(**overrides) -> dict:
    payload = {
        "title": "Food Distribution Drive",
        "description": "Distribute food to underprivileged communities",
        "location": "Mumbai",
        "event_type": "Food Distribution",
        "event_date": (datetime.utcnow() + timedelta(days=7)).isoformat(),
        "max_volunteers": 50,
        "status": "UPCOMING",
    }
    payload.update(overrides)
    return payload


def create_event(client: TestClient, admin_headers: dict, **overrides):
    return client.post(
        "/api/v1/events",
        headers=admin_headers,
        json=event_payload(**overrides),
    )


def create_volunteer_profile(
    client: TestClient,
    volunteer_headers: dict,
) -> dict:
    response = client.post(
        "/api/v1/volunteers",
        headers=volunteer_headers,
        json=volunteer_payload(),
    )
    return response.json()["data"]
