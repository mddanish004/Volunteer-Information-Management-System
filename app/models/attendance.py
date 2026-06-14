import uuid
from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class Attendance(SQLModel, table=True):
    __tablename__ = "attendances"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    volunteer_id: uuid.UUID = Field(foreign_key="volunteers.id", index=True)
    event_id: uuid.UUID = Field(foreign_key="events.id", index=True)
    attendance_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    remarks: str | None = Field(default=None)
