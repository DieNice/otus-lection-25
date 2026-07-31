from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    id: int
    username: str
    email: EmailStr


class OrderCreate(BaseModel):
    price: float


class OrderResponse(BaseModel):
    id: int
    user_id: int
    price: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class BillingAccountCreate(BaseModel):
    user_id: int
    balance: float = 0.0


class BillingTransactionRequest(BaseModel):
    user_id: int
    amount: float
