from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.auth.dependencies import require_admin
from app.database.session import get_session
from app.models.user import User
from app.services import analytics_service
from app.utils.responses import success_response

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview")
def analytics_overview(
    session: Session = Depends(get_session),
    _: User = Depends(require_admin),
):
    data = analytics_service.get_overview(session)
    return success_response("Analytics overview retrieved successfully", data)
