from loguru import logger
from pydantic import BaseModel, EmailStr

from .app import router
from .repo import create_notification


class NotificationMessage(BaseModel):
    email: EmailStr
    subject: str
    message: str


@router.subscriber("notifications")
async def handle_notification(data: NotificationMessage) -> None:
    """Обработчик сообщений из Kafka"""
    logger.info(f"Received notification: {data}")

    # Используем существующую сессию или создаем новую
    from app.db import async_session

    async with async_session() as session:
        await create_notification(session, data.email, data.subject, data.message)
    logger.info(f"Notification saved to database for {data.email}")
