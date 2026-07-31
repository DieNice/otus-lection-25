from fastapi import APIRouter, Depends, HTTPException, Request
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.repo import create_account, create_transaction, get_account, update_balance

from .deps import get_async_session
from .schemas import (
    AccountCreate,
    AccountResponse,
    BalanceResponse,
    TransactionCreate,
    TransactionResponse,
)

billing_router = APIRouter(prefix="/api/v1", tags=["billing"])


@billing_router.get("/protected")
async def protected_endpoint(request: Request):
    logger.info(request.headers)
    user_id = getattr(request.headers, "x-user-id", None)
    logger.info(user_id)
    user_id = request.headers.get("x-user-id")
    logger.info(user_id)
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")

    return {
        "message": "You are authenticated!",
        "user_id": user_id,
        "username": request.headers["x-username"],
        "email": request.headers["x-email"],
    }


@billing_router.post("/accounts")
async def create_account_endpoint(
    account_data: AccountCreate,
    session: AsyncSession = Depends(get_async_session),  # ty:ignore[invalid-argument-type]
) -> AccountResponse:
    """Создание аккаунта для пользователя"""
    existing_account = await get_account(session, account_data.user_id)
    if existing_account:
        raise HTTPException(status_code=400, detail="Account already exists")

    account = await create_account(session, account_data.user_id)
    return AccountResponse(
        id=account.id,
        user_id=account.user_id,
        balance=account.balance,
        created_at=account.created_at,
    )


@billing_router.post("/transactions/deposit")
async def deposit_endpoint(
    transaction: TransactionCreate,
    session: AsyncSession = Depends(get_async_session),  # ty:ignore[invalid-argument-type]
) -> TransactionResponse:
    """Пополнение счета"""
    account = await get_account(session, transaction.user_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    new_balance = account.balance + transaction.amount
    await update_balance(session, account.id, new_balance)

    db_transaction = await create_transaction(
        session, account.id, transaction.amount, "deposit"
    )

    return TransactionResponse(
        id=db_transaction.id,
        account_id=db_transaction.account_id,
        amount=db_transaction.amount,
        type=db_transaction.type,
        created_at=db_transaction.created_at,
    )


@billing_router.post("/transactions/withdraw")
async def withdraw_endpoint(
    transaction: TransactionCreate,
    session: AsyncSession = Depends(get_async_session),  # ty:ignore[invalid-argument-type]
) -> TransactionResponse:
    """Снятие денег со счета"""
    account = await get_account(session, transaction.user_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    if account.balance < transaction.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    new_balance = account.balance - transaction.amount
    await update_balance(session, account.id, new_balance)

    db_transaction = await create_transaction(
        session, account.id, -transaction.amount, "withdraw"
    )

    return TransactionResponse(
        id=db_transaction.id,
        account_id=db_transaction.account_id,
        amount=db_transaction.amount,
        type=db_transaction.type,
        created_at=db_transaction.created_at,
    )


@billing_router.get("/accounts/{user_id}")
async def get_account_endpoint(
    user_id: int,
    session: AsyncSession = Depends(get_async_session),  # ty:ignore[invalid-argument-type]
) -> AccountResponse:
    """Получение информации о счете"""
    account = await get_account(session, user_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return AccountResponse(
        id=account.id,
        user_id=account.user_id,
        balance=account.balance,
        created_at=account.created_at,
    )


@billing_router.get("/accounts/{user_id}/balance")
async def get_balance_endpoint(
    user_id: int,
    session: AsyncSession = Depends(get_async_session),  # ty:ignore[invalid-argument-type]
) -> BalanceResponse:
    """Получение баланса пользователя"""
    account = await get_account(session, user_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return BalanceResponse(user_id=user_id, balance=account.balance)
