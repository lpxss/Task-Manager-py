from fastapi import APIRouter, HTTPException, status, Depends, Header
from typing import Optional, List
from ..auth.jwt_handler import verify_token
from ..storage.database import Database
from ..models.subtask import Subtask, SubtaskCreate, SubtaskUpdate

router = APIRouter(prefix="/tasks/{task_id}/subtasks", tags=["subtasks"])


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


@router.get("", response_model=List[Subtask])
async def get_subtasks(
    task_id: int,
    user_id: int = Depends(get_current_user)
):
    """
    Lista todas as subtasks de uma task
    """
    db = Database()
    
    # Verifica se a task pertence ao usuário
    task = db.get_task_by_id(task_id, user_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task não encontrada"
        )
    
    subtasks = db.get_subtasks_by_task_id(task_id)
    return subtasks


@router.post("", response_model=Subtask, status_code=status.HTTP_201_CREATED)
async def create_subtask(
    task_id: int,
    subtask_data: SubtaskCreate,
    user_id: int = Depends(get_current_user)
):
    """
    Cria uma nova subtask para uma task
    """
    db = Database()
    
    # Verifica se a task pertence ao usuário
    task = db.get_task_by_id(task_id, user_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task não encontrada"
        )
    
    # Validação
    if not subtask_data.title or not subtask_data.title.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O título da subtask é obrigatório"
        )
    
    # Normaliza prioridade
    priority = subtask_data.priority if subtask_data.priority else "MEDIUM"
    if priority not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
        priority = "MEDIUM"
    
    description = subtask_data.description or ""
    due_date_str = None
    if subtask_data.due_date:
        if hasattr(subtask_data.due_date, 'isoformat'):
            due_date_str = subtask_data.due_date.isoformat()
        else:
            due_date_str = str(subtask_data.due_date)
    
    try:
        subtask_id = db.create_subtask(
            task_id=task_id,
            title=subtask_data.title.strip(),
            description=description,
            status="TO_DO",
            priority=priority,
            due_date=due_date_str
        )
        
        subtask = db.get_subtask_by_id(subtask_id, task_id)
        if not subtask:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erro ao criar subtask"
            )
        
        return subtask
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar subtask: {str(e)}"
        )


@router.put("/{subtask_id}", response_model=Subtask)
async def update_subtask(
    task_id: int,
    subtask_id: int,
    subtask_data: SubtaskUpdate,
    user_id: int = Depends(get_current_user)
):
    """
    Atualiza uma subtask
    """
    db = Database()
    
    # Verifica se a task pertence ao usuário
    task = db.get_task_by_id(task_id, user_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task não encontrada"
        )
    
    # Verifica se a subtask existe
    subtask = db.get_subtask_by_id(subtask_id, task_id)
    if not subtask:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subtask não encontrada"
        )
    
    # Prepara dados para atualização
    title = subtask_data.title.strip() if subtask_data.title else None
    description = subtask_data.description if subtask_data.description is not None else None
    status_val = subtask_data.status if subtask_data.status else None
    priority = subtask_data.priority if subtask_data.priority else None
    
    due_date_str = None
    if subtask_data.due_date is not None:
        if hasattr(subtask_data.due_date, 'isoformat'):
            due_date_str = subtask_data.due_date.isoformat()
        else:
            due_date_str = str(subtask_data.due_date) if subtask_data.due_date else None
    
    try:
        success = db.update_subtask(
            subtask_id=subtask_id,
            task_id=task_id,
            title=title,
            description=description,
            status=status_val,
            priority=priority,
            due_date=due_date_str
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erro ao atualizar subtask"
            )
        
        updated_subtask = db.get_subtask_by_id(subtask_id, task_id)
        return updated_subtask
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar subtask: {str(e)}"
        )


@router.delete("/{subtask_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subtask(
    task_id: int,
    subtask_id: int,
    user_id: int = Depends(get_current_user)
):
    """
    Exclui uma subtask
    """
    db = Database()
    
    # Verifica se a task pertence ao usuário
    task = db.get_task_by_id(task_id, user_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task não encontrada"
        )
    
    # Verifica se a subtask existe
    subtask = db.get_subtask_by_id(subtask_id, task_id)
    if not subtask:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subtask não encontrada"
        )
    
    success = db.delete_subtask(subtask_id, task_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao excluir subtask"
        )
    
    return None

