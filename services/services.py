from typing import Sequence

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# Імпортуємо ТВОЮ модель послуги готелю та ТВОЇ схеми
from models.service import Service as HotelService
from schemas.services import ServiceCreate as ServiceCreate
from schemas.services import ServiceUpdate as ServiceUpdate
from settings.db import get_db


class HotelServiceService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self) -> Sequence[HotelService]:
        result = await self.db.execute(select(HotelService))
        return result.scalars().all()

    async def get_by_id(self, service_id: int) -> HotelService | None:
        result = await self.db.execute(
            select(HotelService).where(HotelService.id == service_id)
        )
        return result.scalars().first()

    async def create(self, data: ServiceCreate) -> HotelService:
        # Моделюємо об'єкт через ТВОЇ валідовані поля (name, price, description)
        new_service = HotelService(**data.model_dump())
        self.db.add(new_service)
        await self.db.commit()
        await self.db.refresh(new_service)
        return new_service

    async def update(self, service_id: int, data: ServiceUpdate) -> HotelService | None:
        service = await self.get_by_id(service_id)
        if not service:
            return None

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(service, field, value)

        self.db.add(service)
        await self.db.commit()
        await self.db.refresh(service)
        return service

    async def delete(self, service_id: int) -> bool:
        service = await self.get_by_id(service_id)
        if not service:
            return False

        await self.db.delete(service)
        await self.db.commit()
        return True


# Функція-залежність для роутера
async def get_hotel_service(db: AsyncSession = Depends(get_db)) -> HotelServiceService:
    return HotelServiceService(db)
