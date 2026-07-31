from loguru import logger

from .app import broker
from .repo import create_notification


@broker.subscriber("notifications")
async def handle_notification(data: dict):
    """Обработчик сообщений из Kafka"""
    logger.info(f"Received notification: {data}")

    # Используем существующую сессию или создаем новую
    from app.db import async_session

    async with async_session() as session:
        await create_notification(
            session, data["email"], data["subject"], data["message"]
        )
    logger.info(f"Notification saved to database for {data['email']}")
