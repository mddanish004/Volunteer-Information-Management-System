import uuid

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.auth.dependencies import (
    can_access_volunteer,
    get_current_user,
    require_admin,
)
from app.database.session import get_session
from app.models.user import User
from app.schemas.volunteer import VolunteerCreate, VolunteerUpdate
from app.services import volunteer_service
from app.services.exceptions import ServiceError
from app.utils.responses import error_response, success_response

router = APIRouter(prefix="/volunteers", tags=["volunteers"])


@router.post(
    "",
    summary="Create volunteer profile",
    description="Create a volunteer profile with full name and personal details.",
)
def create_volunteer(
    data: VolunteerCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    try:
        volunteer = volunteer_service.create_volunteer(session, current_user, data)
        return success_response(
            "Volunteer created successfully",
            volunteer_service.build_volunteer_read(session, volunteer),
            201,
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.get("")
def list_volunteers(
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    volunteers = volunteer_service.list_volunteers(session)
    data = [
        volunteer_service.build_volunteer_read(session, v) for v in volunteers
    ]
    return success_response("Volunteers retrieved successfully", data)


@router.get("/profile/me")
def get_my_profile(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    try:
        volunteer = volunteer_service.get_volunteer_by_user(session, current_user.id)
        return success_response(
            "Volunteer profile retrieved successfully",
            volunteer_service.build_volunteer_read(session, volunteer),
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.get("/{volunteer_id}")
def get_volunteer(
    volunteer_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    try:
        volunteer = can_access_volunteer(volunteer_id, current_user, session)
        return success_response(
            "Volunteer retrieved successfully",
            volunteer_service.build_volunteer_read(session, volunteer),
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.put("/{volunteer_id}")
def update_volunteer(
    volunteer_id: uuid.UUID,
    data: VolunteerUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    try:
        volunteer = volunteer_service.get_volunteer(session, volunteer_id)
        volunteer_service.can_modify_volunteer(volunteer, current_user)
        updated = volunteer_service.update_volunteer(session, volunteer, data)
        return success_response(
            "Volunteer updated successfully",
            volunteer_service.build_volunteer_read(session, updated),
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.delete("/{volunteer_id}")
def delete_volunteer(
    volunteer_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    try:
        volunteer = volunteer_service.get_volunteer(session, volunteer_id)
        volunteer_service.delete_volunteer(session, volunteer)
        return success_response("Volunteer deleted successfully")
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)
