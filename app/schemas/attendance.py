import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.models.event_registration import RegistrationStatus


class AttendanceMark(BaseModel):
    volunteer_id: uuid.UUID
    event_id: uuid.UUID
    status: RegistrationStatus = Field(
        description="ATTENDED or ABSENT"
    )
    remarks: str | None = None


class AttendanceRead(BaseModel):
    id: uuid.UUID
    volunteer_id: uuid.UUID
    event_id: uuid.UUID
    attendance_date: datetime
    remarks: str | None

    model_config = {"from_attributes": True}
