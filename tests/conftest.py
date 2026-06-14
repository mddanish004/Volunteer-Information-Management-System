import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlmodel import Session, SQLModel, create_engine

from app.auth.password import hash_password
from app.database.config import get_settings
from app.database.session import get_session
from app.main import app
from app.models.enums import UserRole
from app.models.user import User
from app.models.volunteer import Volunteer

settings = get_settings()
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", settings.DATABASE_URL)

if not TEST_DATABASE_URL:
    pytest.skip(
        "DATABASE_URL or TEST_DATABASE_URL must be set to run tests",
        allow_module_level=True,
    )

engine = create_engine(TEST_DATABASE_URL, echo=False)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    SQLModel.metadata.create_all(engine)
    yield


@pytest.fixture
def session() -> Generator[Session, None, None]:
    with Session(engine) as test_session:
        yield test_session


@pytest.fixture(autouse=True)
def cleanup_tables(session: Session):
    yield
    for table in reversed(SQLModel.metadata.sorted_tables):
        session.exec(delete(table))
    session.commit()


@pytest.fixture
def client(session: Session) -> Generator[TestClient, None, None]:
    def override_get_session():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def volunteer_user(session: Session) -> User:
    user = User(
        full_name="Test Volunteer",
        email="volunteer@test.com",
        password_hash=hash_password("password123"),
        role=UserRole.VOLUNTEER,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def admin_user(session: Session) -> User:
    user = User(
        full_name="Test Admin",
        email="admin@test.com",
        password_hash=hash_password("password123"),
        role=UserRole.ADMIN,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def volunteer_profile(session: Session, volunteer_user: User) -> Volunteer:
    from datetime import date

    volunteer = Volunteer(
        user_id=volunteer_user.id,
        phone_number="9876543210",
        gender="Male",
        age=22,
        occupation="Student",
        college="Test College",
        city="Mumbai",
        state="Maharashtra",
        skills="Teaching",
        joining_date=date(2024, 1, 1),
        emergency_contact="9876543211",
        blood_group="O+",
    )
    session.add(volunteer)
    session.commit()
    session.refresh(volunteer)
    return volunteer
