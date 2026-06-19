from typing import Optional

from pydantic import BaseModel, Field


class ServiceCreate(BaseModel):
    name: str = Field(max_length=100)
    price: float = Field(gt=0)
    description: Optional[str] = Field(default=None, max_length=255)


class ServiceRead(BaseModel):
    id: int
    name: str
    price: float
    description: Optional[str]

    class Config:
        from_attributes = True  # Дозволяє мапити дані з ORM-моделей SQLAlchemy


class ServiceUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=100)
    price: Optional[float] = Field(default=None, gt=0)
    description: Optional[str] = Field(default=None, max_length=255)
