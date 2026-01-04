from fastapi import APIRouter, HTTPException, status, Depends, Header
from typing import Optional
from ..auth.jwt_handler import verify_token
from ..storage.database import Database

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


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


@router.get("/stats")
async def get_dashboard_stats(
    user_id: int = Depends(get_current_user)
):
    """
    Retorna estatísticas do dashboard para o usuário autenticado
    """
    try:
        db = Database()
        
        # Busca todas as tarefas do usuário (criadas ou atribuídas)
        tasks = db.get_tasks_by_user(user_id)
        
        # Calcula estatísticas
        total_tasks = len(tasks)
        in_progress = len([t for t in tasks if t.get("status") == "IN_PROGRESS"])
        done = len([t for t in tasks if t.get("status") == "DONE"])
        to_do = len([t for t in tasks if t.get("status") == "TO_DO"])
        
        # Tarefas próximas do vencimento (próximos 7 dias)
        from datetime import datetime, timedelta, date
        today = date.today()
        next_week = today + timedelta(days=7)
        
        upcoming = []
        for task in tasks:
            due_date_str = task.get("due_date")
            if due_date_str:
                try:
                    if isinstance(due_date_str, str):
                        due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
                    else:
                        due_date = due_date_str
                    
                    if today <= due_date <= next_week and task.get("status") != "DONE":
                        upcoming.append(task)
                except:
                    pass
        
        # Prioridades
        high_priority = len([t for t in tasks if t.get("priority") in ["HIGH", "CRITICAL"] and t.get("status") != "DONE"])
        
        result = {
            "total_tasks": total_tasks,
            "to_do": to_do,
            "in_progress": in_progress,
            "done": done,
            "upcoming": len(upcoming),
            "high_priority": high_priority,
            "completion_rate": round((done / total_tasks * 100) if total_tasks > 0 else 0, 1)
        }
        return result
    except Exception as e:
        raise

