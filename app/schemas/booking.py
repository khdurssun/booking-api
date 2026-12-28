from datetime import datetime, date

from pydantic import BaseModel, ConfigDict, model_validator

from app.models.booking import BookingStatus


class ResourceCreate(BaseModel):
    name: str
    description: str | None = None


class ResourceResponse(ResourceCreate):
    id: int
    is_active: bool
    model_config = ConfigDict(from_attributes=True)


class BookingCreate(BaseModel):
    resource_id: int
    user_name: str
    start_time: datetime
    end_time: datetime

    @model_validator(mode="after")
    def check_dates(self) -> "BookingCreate":
        if self.end_time <= self.start_time:
            raise ValueError("Время окончания должно быть позже времени начала")
        return self


class BookingResponse(BaseModel):
    id: int
    resource_id: int
    user_name: str
    start_time: datetime
    end_time: datetime
    status: BookingStatus
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class TimeSlot(BaseModel):
    start_time: datetime
    end_time: datetime


class AvailabilityResponse(BaseModel):
    resource_id: int
    date: date
    slots: list[TimeSlot]