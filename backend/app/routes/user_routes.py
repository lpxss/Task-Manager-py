from fastapi import APIRouter, HTTPException, status, Depends, Header
from typing import Optional, List
from ..auth.jwt_handler import verify_token
from ..storage.database import Database
from ..models.user import User

router = APIRouter(prefix="/users", tags=["users"])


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


@router.get("", response_model=List[User])
async def get_users(
    user_id: int = Depends(get_current_user)
):
    """Lista todos os usuários (para atribuição de tarefas)"""
    db = Database()
    users = db.get_all_users()
    return [User(id=u["id"], email=u["email"]) for u in users]

