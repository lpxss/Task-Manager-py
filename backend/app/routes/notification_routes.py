from fastapi import APIRouter, HTTPException, status, Depends, Header, Query
from typing import Optional, List
from ..auth.jwt_handler import verify_token
from ..services.notification_service import NotificationService
from ..storage.database import Database
from ..models.notification import Notification

router = APIRouter(prefix="/notifications", tags=["notifications"])


# Dependência para obter o usuário autenticado
async def get_current_user(authorization: Optional[str] = Header(None)):
    """Extrai e valida o token JWT do header Authorization"""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticação ausente",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = authorization.replace("Bearer ", "") if authorization.startswith("Bearer ") else authorization
    
    try:
        payload = verify_token(token)
        return payload["user_id"]
    except HTTPException:
        raise


# Dependência para obter o serviço de notificações
def get_notification_service() -> NotificationService:
    db = Database()
    return NotificationService(db)


@router.get("", response_model=List[Notification])
async def get_notifications(
    unread_only: bool = Query(False, description="Retornar apenas não lidas"),
    user_id: int = Depends(get_current_user),
    notification_service: NotificationService = Depends(get_notification_service)
):
    """Lista notificações do usuário autenticado"""
    notifications = notification_service.get_user_notifications(user_id, unread_only)
    return notifications


@router.get("/count")
async def get_unread_count(
    user_id: int = Depends(get_current_user),
    notification_service: NotificationService = Depends(get_notification_service)
):
    """Retorna contagem de notificações não lidas"""
    count = notification_service.get_unread_count(user_id)
    return {"count": count}


@router.post("/read/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def mark_notification_read(
    notification_id: int,
    user_id: int = Depends(get_current_user),
    notification_service: NotificationService = Depends(get_notification_service)
):
    """Marca uma notificação como lida"""
    notification_service.mark_as_read(notification_id, user_id)
    return None

