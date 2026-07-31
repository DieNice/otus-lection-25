from __future__ import annotations

from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Notification


async def create_notification(
    session: AsyncSession, email: str, subject: str, message: str
):
    notification = Notification(email=email, subject=subject, message=message)
    session.add(notification)
    await session.commit()
    await session.refresh(notification)
    return notification


async def get_notifications_by_user(
    session: AsyncSession, email: str
) -> Sequence[Notification]:
    result = await session.execute(
        select(Notification)
        .where(Notification.email == email)
        .order_by(Notification.created_at.desc())
    )
    return result.scalars().all()
