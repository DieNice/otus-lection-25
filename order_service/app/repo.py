from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .api.schemas import UserCreate
from .models import Order, OrderStatus, User


async def create_user(session: AsyncSession, user_data: UserCreate) -> User:
    db_user = User(username=user_data.username, email=user_data.email)
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    logger.info(f"User created: {db_user.id}")
    return db_user


async def create_order(session: AsyncSession, user_id: int, price: float) -> Order:
    db_order = Order(user_id=user_id, price=price, status=OrderStatus.PENDING)
    session.add(db_order)
    await session.commit()
    await session.refresh(db_order)
    logger.info(f"Order created: {db_order.id} for user {user_id}")
    return db_order


async def update_order_status(
    session: AsyncSession, order_id: int, status: OrderStatus
) -> Order:
    existing_order = await session.execute(select(Order).where(Order.id == order_id))
    order = existing_order.scalar_one_or_none()
    if order:
        order.status = status
        await session.commit()
        await session.refresh(order)
        logger.info(f"Order {order_id} status updated to {status}")
        return order
    raise ValueError


async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
    existing_user = await session.execute(select(User).where(User.id == user_id))
    return existing_user.scalar_one_or_none()
