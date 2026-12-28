from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.booking import (
    BookingCreate,
    BookingResponse,
    ResourceCreate,
    ResourceResponse,
)
from app.services import booking_service

router = APIRouter()


@router.post(
    "/resources",
    response_model=ResourceResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_resource(data: ResourceCreate, db: AsyncSession = Depends(get_db)):
    return await booking_service.create_resource(db, data)


@router.get("/resources", response_model=list[ResourceResponse])
async def list_resources(db: AsyncSession = Depends(get_db)):
    return await booking_service.list_resources(db)


@router.post(
    "/bookings",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_booking(data: BookingCreate, db: AsyncSession = Depends(get_db)):
    return await booking_service.create_booking(db, data)


@router.patch("/bookings/{booking_id}/cancel", response_model=BookingResponse)
async def cancel_booking(booking_id: int, db: AsyncSession = Depends(get_db)):
    return await booking_service.cancel_booking(db, booking_id)