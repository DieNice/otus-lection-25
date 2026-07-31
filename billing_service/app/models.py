import datetime as dt
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, MappedColumn, mapped_column
from sqlalchemy.types import DateTime, Float, Integer, String


class Base(DeclarativeBase): ...


class Account(Base):
    __tablename__ = "accounts"

    id: MappedColumn[int] = mapped_column(primary_key=True, index=True)
    user_id: MappedColumn[int] = mapped_column(unique=True, nullable=False, index=True)
    balance: MappedColumn[float] = MappedColumn(Float, default=0.0)
    created_at: MappedColumn[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(tz=dt.timezone.utc)
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id: MappedColumn[int] = mapped_column(Integer, primary_key=True, index=True)
    account_id: MappedColumn[int] = mapped_column(
        Integer, ForeignKey("accounts.id"), nullable=False
    )
    amount: MappedColumn[float] = mapped_column(Float, nullable=False)
    type: MappedColumn[str] = mapped_column(
        String(20), nullable=False
    )  # "deposit" or "withdraw"
    created_at: MappedColumn[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(tz=dt.timezone.utc)
    )
