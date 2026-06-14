import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.models.event import EventStatus
from app.models.event_registration import RegistrationStatus


class EventCreate(BaseModel):
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    location: str = Field(min_length=1)
    event_type: str = Field(min_length=1)
    event_date: datetime
    max_volunteers: int = Field(gt=0)
    status: EventStatus = EventStatus.UPCOMING


class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    location: str | None = None
    event_type: str | None = None
    event_date: datetime | None = None
    max_volunteers: int | None = Field(default=None, gt=0)
    status: EventStatus | None = None


class EventRead(BaseModel):
    id: uuid.UUID
    title: str
    description: str
    location: str
    event_type: str
    event_date: datetime
    max_volunteers: int
    status: EventStatus

    model_config = {"from_attributes": True}


class ParticipantRead(BaseModel):
    id: uuid.UUID
    volunteer_id: uuid.UUID
    event_id: uuid.UUID
    registration_date: datetime
    status: RegistrationStatus

    model_config = {"from_attributes": True}
