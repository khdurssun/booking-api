from datetime import datetime

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking, BookingStatus, Resource
from app.schemas.booking import BookingCreate, ResourceCreate


async def create_resource(db: AsyncSession, data: ResourceCreate) -> Resource:
    resource = Resource(**data.model_dump())
    db.add(resource)
    await db.flush()
    await db.refresh(resource)
    return resource


async def get_active_resources(db: AsyncSession) -> list[Resource]:
    result = await db.execute(select(Resource).where(Resource.is_active.is_(True)))
    return list(result.scalars().all())


async def get_resource_for_update(db: AsyncSession, resource_id: int) -> Resource | None:
    query = (
        select(Resource)
        .where(Resource.id == resource_id, Resource.is_active.is_(True))
        .with_for_update()
    )
    return (await db.execute(query)).scalar_one_or_none()


async def find_overlapping_booking(
    db: AsyncSession,
    resource_id: int,
    start_time: datetime,
    end_time: datetime,
) -> Booking | None:
    query = select(Booking).where(
        and_(
            Booking.resource_id == resource_id,
            Booking.status != BookingStatus.CANCELLED,
            Booking.start_time < end_time,
            Booking.end_time > start_time,
        )
    )
    return (await db.execute(query)).scalar_one_or_none()

async def list_bookings_for_range(
    db: AsyncSession,
    resource_id: int,
    range_start: datetime,
    range_end: datetime,
) -> list[Booking]:
    query = (
        select(Booking)
        .where(
            and_(
                Booking.resource_id == resource_id,
                Booking.status != BookingStatus.CANCELLED,
                Booking.start_time < range_end,
                Booking.end_time > range_start,
            )
        )
        .order_by(Booking.start_time)
    )
    result = await db.execute(query)
    return list(result.scalars().all())

async def list_bookings(db: AsyncSession, resource_id: int | None = None) -> list[Booking]:
    query = select(Booking).order_by(Booking.start_time.desc())
    if resource_id is not None:
        query = query.where(Booking.resource_id == resource_id)
    result = await db.execute(query)
    return list(result.scalars().all())


async def create_booking(db: AsyncSession, data: BookingCreate) -> Booking:
    booking = Booking(**data.model_dump())
    db.add(booking)
    await db.flush()
    await db.refresh(booking)
    return booking


async def get_booking_by_id(db: AsyncSession, booking_id: int) -> Booking | None:
    return await db.get(Booking, booking_id)