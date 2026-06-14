import uuid
from datetime import date

from pydantic import BaseModel, Field


class VolunteerCreate(BaseModel):
    full_name: str = Field(
        min_length=1,
        description="Full name of the volunteer.",
        examples=["Rahul Sharma"],
    )
    phone_number: str = Field(min_length=1)
    gender: str = Field(min_length=1)
    age: int = Field(gt=0)
    occupation: str = Field(min_length=1)
    college: str = Field(min_length=1)
    city: str = Field(min_length=1)
    state: str = Field(min_length=1)
    skills: str = Field(min_length=1)
    joining_date: date
    emergency_contact: str = Field(min_length=1)
    blood_group: str = Field(min_length=1)


class VolunteerUpdate(BaseModel):
    full_name: str | None = Field(
        default=None,
        min_length=1,
        description="Updated full name of the volunteer.",
    )
    phone_number: str | None = None
    gender: str | None = None
    age: int | None = Field(default=None, gt=0)
    occupation: str | None = None
    college: str | None = None
    city: str | None = None
    state: str | None = None
    skills: str | None = None
    joining_date: date | None = None
    emergency_contact: str | None = None
    blood_group: str | None = None


class VolunteerRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    full_name: str
    phone_number: str
    gender: str
    age: int
    occupation: str
    college: str
    city: str
    state: str
    skills: str
    joining_date: date
    emergency_contact: str
    blood_group: str

    model_config = {"from_attributes": True}
