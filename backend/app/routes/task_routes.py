from fastapi import APIRouter, HTTPException, status, Depends, Header
from typing import Optional, List
from ..auth.jwt_handler import verify_token
from ..services.task_service import TaskService
from ..storage.database import Database
from ..models.task import Task, TaskCreate, TaskUpdate, TaskAssign

router = APIRouter(prefix="/tasks", tags=["tasks"])


# Dependência para obter o usuário autenticado
async def get_current_user(authorization: Optional[str] = Header(None)):
    """
    Extrai e valida o token JWT do header Authorization
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticação ausente",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Remove o prefixo "Bearer " se existir
    token = authorization.replace("Bearer ", "") if authorization.startswith("Bearer ") else authorization
    
    try:
        payload = verify_token(token)
        return payload["user_id"]
    except HTTPException:
        raise


# Dependência para obter o serviço de tarefas
def get_task_service() -> TaskService:
    db = Database()
    return TaskService(db)


@router.get("", response_model=List[Task])
async def get_tasks(
    user_id: int = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """
    Lista todas as tarefas do usuário autenticado
    """
    tasks = task_service.get_user_tasks(user_id)
    return tasks


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    user_id: int = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """
    Cria uma nova tarefa
    
    - **title**: Título da tarefa (obrigatório)
    - **description**: Descrição da tarefa (opcional)
    - **priority**: Prioridade (LOW, MEDIUM, HIGH, CRITICAL) - padrão: MEDIUM
    - **due_date**: Data de vencimento (opcional, formato: YYYY-MM-DD)
    - **assigned_user_ids**: Lista de IDs de usuários para atribuir (opcional)
    """
    try:
        # Validação básica do título
        if not task_data.title or not task_data.title.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="O título da tarefa é obrigatório e não pode estar vazio"
            )
        
        # Validação de prioridade
        if task_data.priority and task_data.priority not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Prioridade deve ser: LOW, MEDIUM, HIGH ou CRITICAL"
            )
        
        # Validação de assigned_user_ids (não modificar task_data diretamente)
        assigned_ids = task_data.assigned_user_ids if task_data.assigned_user_ids is not None else []
        if not isinstance(assigned_ids, list):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="assigned_user_ids deve ser uma lista de inteiros"
            )
        
        # Cria a tarefa
        task = task_service.create_task(user_id, task_data)
        return task
        
    except HTTPException:
        # Re-raise HTTPExceptions (já estão formatadas corretamente)
        raise
    except ValueError as e:
        # Erros de validação de dados
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro de validação: {str(e)}"
        )
    except Exception as e:
        # Erros inesperados - log e retorna erro genérico
        import logging
        logging.error(f"Erro ao criar tarefa: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao criar tarefa. Tente novamente."
        )


@router.put("/{task_id}", response_model=Task)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    user_id: int = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """
    Atualiza uma tarefa existente
    
    - **task_id**: ID da tarefa
    - Campos opcionais:
      - title: Título
      - description: Descrição
      - status: TO_DO, IN_PROGRESS, ou DONE
      - progress: 0-100 (se 100, status vira DONE automaticamente)
      - priority: LOW, MEDIUM, HIGH, CRITICAL
      - due_date: Data de vencimento (YYYY-MM-DD)
    """
    task = task_service.update_task(task_id, user_id, task_data)
    return task


@router.post("/{task_id}/assign", response_model=Task)
async def assign_task(
    task_id: int,
    assign_data: TaskAssign,
    user_id: int = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """
    Atribui uma tarefa a usuários
    
    - **task_id**: ID da tarefa
    - **user_ids**: Lista de IDs de usuários para atribuir
    - Apenas o criador da tarefa pode atribuir usuários
    """
    task = task_service.assign_task(task_id, user_id, assign_data)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    user_id: int = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """
    Exclui uma tarefa
    
    - **task_id**: ID da tarefa a ser excluída
    """
    task_service.delete_task(task_id, user_id)
    return None

