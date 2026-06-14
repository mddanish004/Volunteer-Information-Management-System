from sqlmodel import Session, func, select

from app.models.event import Event, EventStatus
from app.models.event_registration import EventRegistration
from app.models.user import User
from app.models.volunteer import Volunteer


def get_dashboard(session: Session) -> dict:
    total_volunteers = session.exec(
        select(func.count()).select_from(Volunteer)
    ).one()
    total_events = session.exec(
        select(func.count()).select_from(Event)
    ).one()
    total_registrations = session.exec(
        select(func.count()).select_from(EventRegistration)
    ).one()
    active_users = session.exec(
        select(func.count()).select_from(User).where(User.is_active == True)
    ).one()
    return {
        "total_volunteers": total_volunteers,
        "total_events": total_events,
        "total_registrations": total_registrations,
        "active_users": active_users,
    }


def get_all_volunteers(session: Session) -> list[Volunteer]:
    return list(session.exec(select(Volunteer)).all())


def get_all_events(session: Session) -> list[Event]:
    return list(session.exec(select(Event)).all())
