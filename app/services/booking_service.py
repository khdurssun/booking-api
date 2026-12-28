from datetime import UTC, date, datetime, time, timedelta

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking, BookingStatus, Resource
from app.repositories import booking_repo
from app.schemas.booking import (
    AvailabilityResponse,
    BookingCreate,
    ResourceCreate,
    TimeSlot,
)


async def create_resource(db: AsyncSession, data: ResourceCreate) -> Resource:
    resource = await booking_repo.create_resource(db, data)
    await db.commit()
    return resource


async def list_resources(db: AsyncSession) -> list[Resource]:
    return await booking_repo.get_active_resources(db)


async def create_booking(db: AsyncSession, data: BookingCreate) -> Booking:
    resource = await booking_repo.get_resource_for_update(db, data.resource_id)
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ресурс не найден или недоступен",
        )

    overlap = await booking_repo.find_overlapping_booking(
        db, data.resource_id, data.start_time, data.end_time
    )
    if overlap:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Это время уже забронировано",
        )

    booking = await booking_repo.create_booking(db, data)
    await db.commit()
    return booking


async def cancel_booking(db: AsyncSession, booking_id: int) -> Booking:
    booking = await booking_repo.get_booking_by_id(db, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Бронь не найдена")
    if booking.status == BookingStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Бронь уже отменена"
        )

    booking.status = BookingStatus.CANCELLED
    await db.commit()
    await db.refresh(booking)
    return booking


async def list_bookings(db: AsyncSession, resource_id: int | None = None) -> list[Booking]:
    return await booking_repo.list_bookings(db, resource_id=resource_id)


async def get_availability(
    db: AsyncSession,
    resource_id: int,
    target_date: date,
    slot_minutes: int = 60,
    work_start_hour: int = 9,
    work_end_hour: int = 18,
) -> AvailabilityResponse:
    resource = await booking_repo.get_active_resource_by_id(db, resource_id)
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ресурс не найден или недоступен",
        )

    day_start = datetime.combine(target_date, time(work_start_hour, 0), tzinfo=UTC)
    day_end = datetime.combine(target_date, time(work_end_hour, 0), tzinfo=UTC)
    step = timedelta(minutes=slot_minutes)

    bookings = await booking_repo.list_bookings_for_range(db, resource_id, day_start, day_end)

    slots: list[TimeSlot] = []
    cursor = day_start
    while cursor + step <= day_end:
        slot_end = cursor + step
        is_busy = any(b.start_time < slot_end and b.end_time > cursor for b in bookings)
        if not is_busy:
            slots.append(TimeSlot(start_time=cursor, end_time=slot_end))
        cursor = slot_end

    return AvailabilityResponse(resource_id=resource_id, date=target_date, slots=slots)