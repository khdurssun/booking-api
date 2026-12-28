from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking, BookingStatus, Resource
from app.schemas.booking import BookingCreate, ResourceCreate


async def create_resource(db: AsyncSession, data: ResourceCreate) -> Resource:
    resource = Resource(name=data.name, description=data.description)
    db.add(resource)
    await db.flush()
    await db.refresh(resource)
    return resource


async def get_active_resources(db: AsyncSession) -> list[Resource]:
    result = await db.execute(
        select(Resource).where(Resource.is_active.is_(True)).order_by(Resource.id)
    )
    return list(result.scalars().all())


async def get_active_resource_by_id(db: AsyncSession, resource_id: int) -> Resource | None:
    result = await db.execute(
        select(Resource).where(Resource.id == resource_id, Resource.is_active.is_(True))
    )
    return result.scalar_one_or_none()


async def get_resource_for_update(db: AsyncSession, resource_id: int) -> Resource | None:
    result = await db.execute(
        select(Resource)
        .where(Resource.id == resource_id, Resource.is_active.is_(True))
        .with_for_update()
    )
    return result.scalar_one_or_none()


async def find_overlapping_booking(
    db: AsyncSession,
    resource_id: int,
    start_time: datetime,
    end_time: datetime,
) -> Booking | None:
    result = await db.execute(
        select(Booking).where(
            Booking.resource_id == resource_id,
            Booking.status != BookingStatus.CANCELLED,
            Booking.start_time < end_time,
            Booking.end_time > start_time,
        )
    )
    return result.scalars().first()


async def create_booking(db: AsyncSession, data: BookingCreate) -> Booking:
    booking = Booking(
        resource_id=data.resource_id,
        user_name=data.user_name,
        start_time=data.start_time,
        end_time=data.end_time,
    )
    db.add(booking)
    await db.flush()
    await db.refresh(booking)
    return booking


async def get_booking_by_id(db: AsyncSession, booking_id: int) -> Booking | None:
    result = await db.execute(select(Booking).where(Booking.id == booking_id))
    return result.scalar_one_or_none()


async def list_bookings(db: AsyncSession, resource_id: int | None = None) -> list[Booking]:
    query = select(Booking).order_by(Booking.start_time.desc())
    if resource_id is not None:
        query = query.where(Booking.resource_id == resource_id)
    result = await db.execute(query)
    return list(result.scalars().all())


async def list_bookings_for_range(
    db: AsyncSession,
    resource_id: int,
    start_time: datetime,
    end_time: datetime,
) -> list[Booking]:
    result = await db.execute(
        select(Booking).where(
            Booking.resource_id == resource_id,
            Booking.status != BookingStatus.CANCELLED,
            Booking.start_time < end_time,
            Booking.end_time > start_time,
        )
    )
    return list(result.scalars().all())