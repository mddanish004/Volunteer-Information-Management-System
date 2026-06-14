import uuid
from datetime import date

from sqlmodel import Field, SQLModel


class Volunteer(SQLModel, table=True):
    __tablename__ = "volunteers"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="users.id", unique=True, index=True)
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
