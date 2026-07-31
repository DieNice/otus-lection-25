from aiokafka import AIOKafkaProducer
import json
from loguru import logger
from app.config import config


class KafkaProducer:
    def __init__(self):
        self.producer = None

    async def start(self):
        self.producer = AIOKafkaProducer(
            bootstrap_servers=config.kafka_bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        )
        await self.producer.start()
        logger.info("Kafka producer started")

    async def stop(self):
        if self.producer:
            await self.producer.stop()
            logger.info("Kafka producer stopped")

    async def send_notification(self, email: str, subject: str, message: str) -> None:
        if not self.producer:
            raise Exception("Kafka producer not started")

        message_data = {"email": email, "subject": subject, "message": message}

        await self.producer.send("notifications", value=message_data)
        logger.info(f"Notification sent to Kafka: {email}")


kafka_producer = KafkaProducer()
