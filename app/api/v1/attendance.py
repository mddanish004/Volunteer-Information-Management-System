import uuid

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.auth.dependencies import get_current_user, require_admin
from app.database.session import get_session
from app.models.user import User
from app.schemas.attendance import AttendanceMark, AttendanceRead
from app.services import attendance_service
from app.services.exceptions import ServiceError
from app.utils.responses import error_response, success_response

router = APIRouter(prefix="/attendance", tags=["attendance"])


@router.post("/mark")
def mark_attendance(
    data: AttendanceMark,
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    try:
        attendance = attendance_service.mark_attendance(session, data)
        return success_response(
            "Attendance marked successfully",
            AttendanceRead.model_validate(attendance).model_dump(mode="json"),
            201,
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.get("/event/{event_id}")
def get_event_attendance(
    event_id: uuid.UUID,
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    records = attendance_service.get_attendance_by_event(session, event_id)
    data = [
        AttendanceRead.model_validate(r).model_dump(mode="json") for r in records
    ]
    return success_response("Event attendance retrieved successfully", data)


@router.get("/volunteer/{volunteer_id}")
def get_volunteer_attendance(
    volunteer_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    try:
        records = attendance_service.get_attendance_by_volunteer(
            session, volunteer_id, current_user
        )
        data = [
            AttendanceRead.model_validate(r).model_dump(mode="json") for r in records
        ]
        return success_response("Volunteer attendance retrieved successfully", data)
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)
