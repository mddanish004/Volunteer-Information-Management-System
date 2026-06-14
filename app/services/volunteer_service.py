import uuid

from sqlmodel import Session, select

from app.models.enums import UserRole
from app.models.user import User
from app.models.volunteer import Volunteer
from app.schemas.volunteer import VolunteerCreate, VolunteerRead, VolunteerUpdate
from app.services.exceptions import ServiceError


def build_volunteer_read(session: Session, volunteer: Volunteer) -> dict:
    user = session.get(User, volunteer.user_id)
    data = volunteer.model_dump()
    data["full_name"] = user.full_name if user else ""
    return VolunteerRead.model_validate(data).model_dump(mode="json")


def create_volunteer(
    session: Session,
    user: User,
    data: VolunteerCreate,
) -> Volunteer:
    existing = session.exec(
        select(Volunteer).where(Volunteer.user_id == user.id)
    ).first()
    if existing:
        raise ServiceError("Volunteer profile already exists", 409)
    volunteer_data = data.model_dump(exclude={"full_name"})
    volunteer = Volunteer(user_id=user.id, **volunteer_data)
    user.full_name = data.full_name
    session.add(volunteer)
    session.add(user)
    session.commit()
    session.refresh(volunteer)
    return volunteer


def list_volunteers(session: Session) -> list[Volunteer]:
    return list(session.exec(select(Volunteer)).all())


def get_volunteer(session: Session, volunteer_id: uuid.UUID) -> Volunteer:
    volunteer = session.get(Volunteer, volunteer_id)
    if volunteer is None:
        raise ServiceError("Volunteer not found", 404)
    return volunteer


def get_volunteer_by_user(session: Session, user_id: uuid.UUID) -> Volunteer:
    volunteer = session.exec(
        select(Volunteer).where(Volunteer.user_id == user_id)
    ).first()
    if volunteer is None:
        raise ServiceError("Volunteer profile not found", 404)
    return volunteer


def update_volunteer(
    session: Session,
    volunteer: Volunteer,
    data: VolunteerUpdate,
) -> Volunteer:
    update_data = data.model_dump(exclude_unset=True)
    full_name = update_data.pop("full_name", None)
    for key, value in update_data.items():
        setattr(volunteer, key, value)
    if full_name is not None:
        user = session.get(User, volunteer.user_id)
        if user:
            user.full_name = full_name
            session.add(user)
    session.add(volunteer)
    session.commit()
    session.refresh(volunteer)
    return volunteer


def delete_volunteer(session: Session, volunteer: Volunteer) -> None:
    user = session.get(User, volunteer.user_id)
    session.delete(volunteer)
    if user:
        user.is_active = False
        session.add(user)
    session.commit()


def can_modify_volunteer(
    volunteer: Volunteer,
    current_user: User,
) -> None:
    if current_user.role != UserRole.ADMIN and volunteer.user_id != current_user.id:
        raise ServiceError("Not authorized to modify this volunteer profile", 403)
