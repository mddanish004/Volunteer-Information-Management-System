from enum import Enum
import uuid
from datetime import datetime

from sqlmodel import Field, SQLModel


class EventStatus(str, Enum):
    UPCOMING = "UPCOMING"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class Event(SQLModel, table=True):
    __tablename__ = "events"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str
    description: str
    location: str
    event_type: str
    event_date: datetime
    max_volunteers: int
    status: EventStatus = Field(default=EventStatus.UPCOMING)
