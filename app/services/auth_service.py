from sqlmodel import Session, select

from app.auth.jwt import create_access_token
from app.auth.password import hash_password, verify_password
from app.models.user import User
from app.schemas.auth import UserLogin, UserRegister
from app.services.exceptions import ServiceError


def register_user(session: Session, data: UserRegister) -> User:
    existing = session.exec(select(User).where(User.email == data.email)).first()
    if existing:
        raise ServiceError("Email already registered", 409)
    user = User(
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=data.role,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def login_user(session: Session, data: UserLogin) -> dict:
    user = session.exec(select(User).where(User.email == data.email)).first()
    if user is None or not verify_password(data.password, user.password_hash):
        raise ServiceError("Invalid email or password", 401)
    if not user.is_active:
        raise ServiceError("User account is inactive", 403)
    token = create_access_token(user.id)
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role.value,
        "id": str(user.id),
        "full_name": user.full_name,
        "email": user.email,
    }


def get_user_me(user: User) -> User:
    return user
