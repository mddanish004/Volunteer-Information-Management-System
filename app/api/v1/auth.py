from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.auth.dependencies import get_current_user
from app.database.session import get_session
from app.schemas.auth import UserLogin, UserRead, UserRegister
from app.services import auth_service
from app.services.exceptions import ServiceError
from app.utils.responses import error_response, success_response

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    summary="Register a new user",
    description=(
        "Register a new user with a full name and role. "
        "Both ADMIN and VOLUNTEER users must provide `full_name`. "
        "Set `role` to `ADMIN` for admin users or `VOLUNTEER` for volunteers. "
        "If `role` is omitted, the user is registered as `VOLUNTEER`."
    ),
    response_description="User registered with name and selected role",
)
def register(data: UserRegister, session: Session = Depends(get_session)):
    try:
        user = auth_service.register_user(session, data)
        role_label = "Admin" if user.role.value == "ADMIN" else "Volunteer"
        return success_response(
            f"{role_label} registered successfully",
            UserRead.model_validate(user).model_dump(mode="json"),
            201,
        )
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.post("/login")
def login(data: UserLogin, session: Session = Depends(get_session)):
    try:
        token_data = auth_service.login_user(session, data)
        role_label = "Admin" if token_data["role"] == "ADMIN" else "Volunteer"
        return success_response(f"{role_label} login successful", token_data)
    except ServiceError as e:
        return error_response(e.message, status_code=e.status_code)


@router.get("/me")
def get_me(current_user=Depends(get_current_user)):
    user = auth_service.get_user_me(current_user)
    return success_response(
        "User retrieved successfully",
        UserRead.model_validate(user).model_dump(mode="json"),
    )
