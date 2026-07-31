from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class AccountCreate(BaseModel):
    """Схема для создания аккаунта"""

    user_id: int = Field(description="ID пользователя", gt=0)


class AccountResponse(BaseModel):
    """Схема ответа с информацией об аккаунте"""

    id: int = Field(description="ID аккаунта")
    user_id: int = Field(description="ID пользователя")
    balance: float = Field(description="Текущий баланс")
    created_at: datetime = Field(description="Дата создания")


class TransactionCreate(BaseModel):
    """Схема для создания транзакции"""

    user_id: int = Field(description="ID пользователя", gt=0)
    amount: float = Field(description="Сумма транзакции", gt=0)


class TransactionResponse(BaseModel):
    """Схема ответа с информацией о транзакции"""

    id: int = Field(description="ID транзакции")
    account_id: int = Field(description="ID аккаунта")
    amount: float = Field(
        description="Сумма транзакции (положительная для пополнения, отрицательная для снятия)",
    )
    type: str = Field(description="Тип транзакции: deposit или withdraw")
    created_at: datetime = Field(description="Дата создания")


class BalanceResponse(BaseModel):
    """Схема ответа с балансом пользователя"""

    user_id: int = Field(description="ID пользователя")
    balance: float = Field(description="Текущий баланс")
