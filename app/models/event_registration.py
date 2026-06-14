from enum import Enum
import uuid
from datetime import datetime, timezone

from sqlmodel import Field, SQLModel, UniqueConstraint


class RegistrationStatus(str, Enum):
    REGISTERED = "REGISTERED"
    ATTENDED = "ATTENDED"
    ABSENT = "ABSENT"


class EventRegistration(SQLModel, table=True):
    __tablename__ = "event_registrations"
    __table_args__ = (
        UniqueConstraint("volunteer_id", "event_id", name="uq_volunteer_event"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    volunteer_id: uuid.UUID = Field(foreign_key="volunteers.id", index=True)
    event_id: uuid.UUID = Field(foreign_key="events.id", index=True)
    registration_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    status: RegistrationStatus = Field(default=RegistrationStatus.REGISTERED)
