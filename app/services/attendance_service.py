import uuid

from sqlmodel import Session, select

from app.models.attendance import Attendance
from app.models.enums import UserRole
from app.models.event_registration import EventRegistration, RegistrationStatus
from app.models.user import User
from app.models.volunteer import Volunteer
from app.schemas.attendance import AttendanceMark
from app.services.exceptions import ServiceError


def mark_attendance(
    session: Session,
    data: AttendanceMark,
) -> Attendance:
    if data.status not in (RegistrationStatus.ATTENDED, RegistrationStatus.ABSENT):
        raise ServiceError("Status must be ATTENDED or ABSENT", 400)
    volunteer = session.get(Volunteer, data.volunteer_id)
    if volunteer is None:
        raise ServiceError("Volunteer not found", 404)
    registration = session.exec(
        select(EventRegistration).where(
            EventRegistration.volunteer_id == data.volunteer_id,
            EventRegistration.event_id == data.event_id,
        )
    ).first()
    if registration is None:
        raise ServiceError("Volunteer is not registered for this event", 400)
    registration.status = data.status
    session.add(registration)
    attendance = Attendance(
        volunteer_id=data.volunteer_id,
        event_id=data.event_id,
        remarks=data.remarks,
    )
    session.add(attendance)
    session.commit()
    session.refresh(attendance)
    return attendance


def get_attendance_by_event(
    session: Session,
    event_id: uuid.UUID,
) -> list[Attendance]:
    return list(
        session.exec(
            select(Attendance).where(Attendance.event_id == event_id)
        ).all()
    )


def get_attendance_by_volunteer(
    session: Session,
    volunteer_id: uuid.UUID,
    current_user: User,
) -> list[Attendance]:
    volunteer = session.get(Volunteer, volunteer_id)
    if volunteer is None:
        raise ServiceError("Volunteer not found", 404)
    if current_user.role != UserRole.ADMIN and volunteer.user_id != current_user.id:
        raise ServiceError("Not authorized to view this attendance", 403)
    return list(
        session.exec(
            select(Attendance).where(Attendance.volunteer_id == volunteer_id)
        ).all()
    )
