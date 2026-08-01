from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class NotificationCreate(BaseModel):
    """Схема для создания уведомления"""

    email: EmailStr = Field(description="Email получателя")
    subject: str = Field(description="Тема письма", min_length=1, max_length=255)
    message: str = Field(description="Текст письма", min_length=1)


class NotificationResponse(BaseModel):
    """Схема ответа с информацией об уведомлении"""

    id: int = Field(description="ID уведомления")
    email: str = Field(description="Email получателя")
    subject: str = Field(description="Тема письма")
    message: str = Field(description="Текст письма")
    created_at: datetime = Field(description="Дата создания")


class NotificationListResponse(BaseModel):
    """Список схем с информацией об уведомлениях"""

    notifications: list[NotificationResponse]
