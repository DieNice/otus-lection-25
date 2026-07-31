from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, MappedColumn, mapped_column, relationship
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime


class Base(DeclarativeBase):
    pass


class OrderStatus(enum.StrEnum):
    """Статусы заказа"""

    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class User(Base):
    """Модель пользователя (Bounded context)"""

    __tablename__ = "users"
    id: MappedColumn[int] = mapped_column(primary_key=True)
    username: MappedColumn[int] = mapped_column(nullable=False)
    email: MappedColumn[str] = mapped_column()
    created_at: MappedColumn[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    orders: MappedColumn[list[Order]] = relationship()  # ty:ignore[invalid-assignment]


class Order(Base):
    """Модель заказа"""

    __tablename__ = "orders"

    id: MappedColumn[int] = mapped_column(primary_key=True)
    user_id: MappedColumn[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    price: MappedColumn[float] = mapped_column(nullable=False)
    status: MappedColumn[OrderStatus] = mapped_column(default=OrderStatus.PENDING)
    created_at: MappedColumn[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
