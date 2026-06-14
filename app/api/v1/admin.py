from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.auth.dependencies import require_admin
from app.database.session import get_session
from app.models.user import User
from app.schemas.event import EventRead
from app.services import admin_service, volunteer_service
from app.utils.responses import success_response

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/dashboard")
def admin_dashboard(
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    data = admin_service.get_dashboard(session)
    return success_response("Dashboard data retrieved successfully", data)


@router.get("/volunteers")
def admin_volunteers(
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    volunteers = admin_service.get_all_volunteers(session)
    data = [
        volunteer_service.build_volunteer_read(session, v) for v in volunteers
    ]
    return success_response("Volunteers retrieved successfully", data)


@router.get("/events")
def admin_events(
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    events = admin_service.get_all_events(session)
    data = [EventRead.model_validate(e).model_dump(mode="json") for e in events]
    return success_response("Events retrieved successfully", data)
