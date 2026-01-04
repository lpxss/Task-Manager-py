from typing import List
from fastapi import HTTPException, status
from datetime import datetime
from ..storage.database import Database
from ..models.notification import Notification


class NotificationService:
    def __init__(self, db: Database):
        self.db = db

    def get_user_notifications(self, user_id: int, unread_only: bool = False) -> List[Notification]:
        """Retorna notificações do usuário"""
        notifications = self.db.get_notifications_by_user(user_id, unread_only)
        return [self._dict_to_notification(n) for n in notifications]

    def mark_as_read(self, notification_id: int, user_id: int) -> bool:
        """Marca uma notificação como lida"""
        updated = self.db.mark_notification_read(notification_id, user_id)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notificação não encontrada"
            )
        return True

    def get_unread_count(self, user_id: int) -> int:
        """Retorna contagem de notificações não lidas"""
        return self.db.get_unread_notification_count(user_id)

    def _dict_to_notification(self, notification_dict: dict) -> Notification:
        """Converte um dicionário em um objeto Notification"""
        created_at = notification_dict.get("created_at")
        if isinstance(created_at, str):
            try:
                if "T" in created_at:
                    created_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                else:
                    created_at = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
            except (ValueError, AttributeError):
                pass

        return Notification(
            id=notification_dict["id"],
            user_id=notification_dict["user_id"],
            message=notification_dict["message"],
            read=bool(notification_dict.get("read", 0)),
            created_at=created_at
        )

