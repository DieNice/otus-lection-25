from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Account, Transaction


async def get_account(session: AsyncSession, user_id: int) -> Account | None:
    result = await session.execute(select(Account).where(Account.user_id == user_id))
    return result.scalar_one_or_none()


async def create_account(session: AsyncSession, user_id: int) -> Account:
    account = Account(user_id=user_id, balance=0.0)
    session.add(account)
    await session.commit()
    await session.refresh(account)
    return account


async def update_balance(
    session: AsyncSession, account_id: int, new_balance: float
) -> Account | None:
    account = await session.get(Account, account_id)
    if account:
        account.balance = new_balance
        await session.commit()
        await session.refresh(account)
    return account


async def create_transaction(
    session: AsyncSession, account_id: int, amount: float, type: str
) -> Transaction:
    transaction = Transaction(account_id=account_id, amount=amount, type=type)
    session.add(transaction)
    await session.commit()
    await session.refresh(transaction)
    return transaction
