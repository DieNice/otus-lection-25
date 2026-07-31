import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import config
from app.repo import create_order, create_user, get_user_by_id, update_order_status

from ..db import async_session as get_session
from ..kafka_producer import kafka_producer
from ..models import Order, OrderStatus
from .schemas import OrderCreate, OrderResponse, UserCreate

order_router = APIRouter(prefix="/orders", tags=["orders"])


@order_router.post("/", response_model=OrderResponse)
async def create_order_route(
    order_data: OrderCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),  # ty:ignore[invalid-argument-type]
):
    logger.info(request.headers)
    user_id = request.headers.get("x-user-id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    username = request.headers["x-username"]
    email = request.headers["x-email"]
    # Создаем заказ со статусом PENDING

    existing_user = await get_user_by_id(session, int(user_id))
    if not existing_user:
        await create_user(
            session, UserCreate(id=int(user_id), email=email, username=username)
        )

    order = await create_order(session, int(user_id), order_data.price)

    # 1 этап: Снимаем деньги через биллинг
    billing_success = False
    async with httpx.AsyncClient() as client:
        try:
            transaction_data = {"user_id": int(user_id), "amount": order_data.price}
            response = await client.post(
                f"{config.billing_service_url}/transactions/withdraw",
                json=transaction_data,
            )
            response.raise_for_status()
            billing_success = True
            logger.info(f"Payment successful for order {order.id}")
        except Exception as e:
            logger.error(f"Payment failed for order {order.id}: {e}")
            billing_success = False

    # Обновляем статус заказа
    if billing_success:
        order = await update_order_status(session, order.id, OrderStatus.COMPLETED)
        subject = "🎉 Заказ успешно оформлен!"
        message = f"Ваш заказ #{order.id} на сумму {order.price} руб. успешно оплачен. Спасибо за покупку!"
    else:
        order = await update_order_status(session, order.id, OrderStatus.FAILED)
        subject = "😢 Ошибка оплаты заказа"
        message = f"К сожалению, оплата заказа #{order.id} на сумму {order.price} руб. не прошла. Пожалуйста, попробуйте позже."

    # 2 этап: Отправляем уведомление через Kafka
    await kafka_producer.send_notification(
        email=email, subject=subject, message=message
    )

    return order


@order_router.get("/", response_model=list[OrderResponse])
async def get_orders(
    user_id: int,
    request: Request,
    session: AsyncSession = Depends(get_session),  # ty:ignore[invalid-argument-type]
):
    # Проверяем существование пользователя
    user = await get_user_by_id(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    orders = await session.execute(select(Order).where(Order.user_id == user_id))
    list_orders = orders.all()
    return list_orders
