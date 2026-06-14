import uuid

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.auth.dependencies import get_current_user, get_current_volunteer, require_admin
from app.database.session import get_session
from app.models.user import User
from app.models.volunteer import Volunteer
from app.schemas.event import (
    EventCreate,
    EventRead,
    EventUpdate,
    ParticipantRead,
)
from app.services import event_service
from app.services.exceptions import ServiceError
from app.utils.responses import error_response, success_response

router = APIRouter(prefix="/events", tags=["events"])


@router.post("")
def create_event(
    data: EventCreate,
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    try:
        event = event_service.create_event(session, data)
        return success_response(
            "Event created successfully",
            EventRead.model_validate(event).model_dump(mode="json"),
            201,
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.get("")
def list_events(
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    events = event_service.list_events(session)
    data = [EventRead.model_validate(e).model_dump(mode="json") for e in events]
    return success_response("Events retrieved successfully", data)


@router.get("/{event_id}")
def get_event(
    event_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    try:
        event = event_service.get_event(session, event_id)
        return success_response(
            "Event retrieved successfully",
            EventRead.model_validate(event).model_dump(mode="json"),
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.put("/{event_id}")
def update_event(
    event_id: uuid.UUID,
    data: EventUpdate,
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    try:
        event = event_service.get_event(session, event_id)
        updated = event_service.update_event(session, event, data)
        return success_response(
            "Event updated successfully",
            EventRead.model_validate(updated).model_dump(mode="json"),
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.delete("/{event_id}")
def delete_event(
    event_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    try:
        event = event_service.get_event(session, event_id)
        event_service.delete_event(session, event)
        return success_response("Event deleted successfully")
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.post("/{event_id}/register")
def register_for_event(
    event_id: uuid.UUID,
    session: Session = Depends(get_session),
    volunteer: Volunteer = Depends(get_current_volunteer),
):
    try:
        event = event_service.get_event(session, event_id)
        registration = event_service.register_for_event(session, event, volunteer)
        return success_response(
            "Registered for event successfully",
            ParticipantRead.model_validate(registration).model_dump(mode="json"),
            201,
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.get("/{event_id}/participants")
def get_participants(
    event_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    try:
        event_service.get_event(session, event_id)
        participants = event_service.get_event_participants(session, event_id)
        data = [
            ParticipantRead.model_validate(p).model_dump(mode="json")
            for p in participants
        ]
        return success_response("Participants retrieved successfully", data)
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)
