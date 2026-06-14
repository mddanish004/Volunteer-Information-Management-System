from sqlmodel import Session, func, select

from app.models.event import Event, EventStatus
from app.models.event_registration import EventRegistration
from app.models.volunteer import Volunteer


def get_overview(session: Session) -> dict:
    total_volunteers = session.exec(
        select(func.count()).select_from(Volunteer)
    ).one()
    total_events = session.exec(
        select(func.count()).select_from(Event)
    ).one()
    completed_events = session.exec(
        select(func.count())
        .select_from(Event)
        .where(Event.status == EventStatus.COMPLETED)
    ).one()
    total_registrations = session.exec(
        select(func.count()).select_from(EventRegistration)
    ).one()
    return {
        "total_volunteers": total_volunteers,
        "total_events": total_events,
        "completed_events": completed_events,
        "total_registrations": total_registrations,
    }
