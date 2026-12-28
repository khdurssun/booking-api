from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking, BookingStatus, Resource
from app.repositories import booking_repo
from app.schemas.booking import BookingCreate, ResourceCreate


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