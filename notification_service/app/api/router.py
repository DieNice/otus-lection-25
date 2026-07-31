from fastapi import APIRouter, HTTPException, Request
from loguru import logger

example_router = APIRouter(prefix="/api/v1", tags=["auth"])


@example_router.get("/protected")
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


@app.post("/notifications", response_model=NotificationResponse)
async def create_notification_endpoint(
    notification: NotificationCreate,
    session: AsyncSession = Depends(get_session)
):
    """Создание уведомления в БД"""
    db_notification = await create_notification(
        session,
        notification.email,
        notification.subject,
        notification.message
    )
    
    return NotificationResponse(
        id=db_notification.id,
        email=db_notification.email,
        subject=db_notification.subject,
        message=db_notification.message,
        created_at=db_notification.created_at
    )

@app.get("/notifications", response_model=NotificationListResponse)
async def get_notifications_endpoint(
    email: str,
    session: AsyncSession = Depends(get_session)
):
    """Получение списка уведомлений по email"""
    notifications = await get_notifications_by_user(session, email)
    
    return NotificationListResponse(
        notifications=[
            NotificationResponse(
                id=n.id,
                email=n.email,
                subject=n.subject,
                message=n.message,
                created_at=n.created_at
            )
            for n in notifications
        ]
    )