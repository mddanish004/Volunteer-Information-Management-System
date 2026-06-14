import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.enums import UserRole


class UserRegister(BaseModel):
    full_name: str = Field(
        min_length=1,
        description="Full name of the user. Required for both ADMIN and VOLUNTEER registration.",
        examples=["Rahul Sharma", "Admin User"],
    )
    email: EmailStr = Field(examples=["rahul@example.com"])
    password: str = Field(min_length=6, examples=["password123"])
    role: UserRole = Field(
        default=UserRole.VOLUNTEER,
        description="User role. Use ADMIN for admin access or VOLUNTEER for volunteer access.",
        examples=["ADMIN", "VOLUNTEER"],
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "full_name": "Admin User",
                    "email": "admin@example.com",
                    "password": "password123",
                    "role": "ADMIN",
                },
                {
                    "full_name": "Rahul Sharma",
                    "email": "rahul@example.com",
                    "password": "password123",
                    "role": "VOLUNTEER",
                },
            ]
        }
    }


class UserLogin(BaseModel):
    email: EmailStr = Field(examples=["admin@example.com"])
    password: str = Field(examples=["password123"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: UserRole
    id: uuid.UUID
    full_name: str
    email: EmailStr


class UserRead(BaseModel):
    id: uuid.UUID
    full_name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
