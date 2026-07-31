import datetime as dt
from datetime import datetime

from sqlalchemy.orm import DeclarativeBase, MappedColumn, mapped_column
from sqlalchemy.types import DateTime, String, Text


class Base(DeclarativeBase): ...


class Notification(Base):
    __tablename__ = "notifications"

    id: MappedColumn[int] = mapped_column(primary_key=True)
    email: MappedColumn[str] = mapped_column(String(255), nullable=False, index=True)
    subject: MappedColumn[str] = mapped_column(String(255), nullable=False)
    message: MappedColumn[str] = mapped_column(Text, nullable=False)
    created_at: MappedColumn[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(tz=dt.timezone.utc)
    )
