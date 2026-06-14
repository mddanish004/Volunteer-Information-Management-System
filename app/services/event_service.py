import uuid

from sqlmodel import Session, func, select

from app.models.event import Event, EventStatus
from app.models.event_registration import EventRegistration, RegistrationStatus
from app.models.volunteer import Volunteer
from app.schemas.event import EventCreate, EventUpdate
from app.services.exceptions import ServiceError


def create_event(session: Session, data: EventCreate) -> Event:
    event = Event(**data.model_dump())
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


def list_events(session: Session) -> list[Event]:
    return list(session.exec(select(Event)).all())


def get_event(session: Session, event_id: uuid.UUID) -> Event:
    event = session.get(Event, event_id)
    if event is None:
        raise ServiceError("Event not found", 404)
    return event


def update_event(
    session: Session,
    event: Event,
    data: EventUpdate,
) -> Event:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(event, key, value)
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


def delete_event(session: Session, event: Event) -> None:
    session.delete(event)
    session.commit()


def register_for_event(
    session: Session,
    event: Event,
    volunteer: Volunteer,
) -> EventRegistration:
    if event.status in (EventStatus.CANCELLED, EventStatus.COMPLETED):
        raise ServiceError("Cannot register for cancelled or completed events", 400)
    existing = session.exec(
        select(EventRegistration).where(
            EventRegistration.volunteer_id == volunteer.id,
            EventRegistration.event_id == event.id,
        )
    ).first()
    if existing:
        raise ServiceError("Already registered for this event", 409)
    count = session.exec(
        select(func.count()).select_from(EventRegistration).where(
            EventRegistration.event_id == event.id
        )
    ).one()
    if count >= event.max_volunteers:
        raise ServiceError("Event has reached maximum volunteer capacity", 400)
    registration = EventRegistration(
        volunteer_id=volunteer.id,
        event_id=event.id,
    )
    session.add(registration)
    session.commit()
    session.refresh(registration)
    return registration


def get_event_participants(
    session: Session,
    event_id: uuid.UUID,
) -> list[EventRegistration]:
    return list(
        session.exec(
            select(EventRegistration).where(EventRegistration.event_id == event_id)
        ).all()
    )
