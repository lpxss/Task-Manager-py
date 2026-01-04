from typing import List, Optional
from fastapi import HTTPException, status
from datetime import datetime, date
from ..storage.database import Database
from ..models.task import Task, TaskCreate, TaskUpdate, TaskAssign


class TaskService:
    def __init__(self, db: Database):
        self.db = db

    def create_task(self, user_id: int, task_data: TaskCreate) -> Task:
        """Cria uma nova tarefa"""
        # Valida título
        if not task_data.title or not task_data.title.strip():
            raise ValueError("O título da tarefa é obrigatório")
        
        # Valida e normaliza prioridade (não modificar task_data diretamente)
        priority = task_data.priority if task_data.priority else "MEDIUM"
        if priority not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            priority = "MEDIUM"
        
        # Normaliza description
        description = task_data.description or ""
        
        # Converte due_date para string se existir
        due_date_str = None
        if task_data.due_date:
            if isinstance(task_data.due_date, date):
                due_date_str = task_data.due_date.isoformat()
            elif isinstance(task_data.due_date, str):
                due_date_str = task_data.due_date
            else:
                due_date_str = str(task_data.due_date)
        
        # Normaliza assigned_user_ids
        if task_data.assigned_user_ids is None:
            assigned_ids = []
        elif isinstance(task_data.assigned_user_ids, list):
            assigned_ids = task_data.assigned_user_ids
        else:
            assigned_ids = []
        
        # Cria a tarefa no banco
        try:
            task_id = self.db.create_task(
                user_id=user_id,
                title=task_data.title.strip(),
                description=description,
                status="TO_DO",
                progress=0,
                priority=priority,
                due_date=due_date_str
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao salvar tarefa no banco de dados: {str(e)}"
            )
        
        # Atribui usuários se fornecidos
        if assigned_ids:
            try:
                # Valida que os IDs são inteiros
                validated_ids = []
                for uid in assigned_ids:
                    try:
                        validated_ids.append(int(uid))
                    except (ValueError, TypeError):
                        continue  # Ignora IDs inválidos
                
                if validated_ids:
                    self.db.assign_task_to_users(task_id, validated_ids)
                    # Cria notificações para usuários atribuídos
                    for assigned_user_id in validated_ids:
                        if assigned_user_id != user_id:  # Não notifica o criador
                            try:
                                self.db.create_notification(
                                    assigned_user_id,
                                    f"Você foi atribuído à tarefa: {task_data.title}"
                                )
                            except Exception:
                                # Log mas não falha se não conseguir criar notificação
                                pass
            except Exception as e:
                # Se falhar ao atribuir, continua (a tarefa já foi criada)
                import logging
                logging.warning(f"Erro ao atribuir usuários à tarefa {task_id}: {str(e)}")
        
        # Busca a tarefa criada
        task = self.db.get_task_by_id(task_id, user_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Tarefa criada mas não foi possível recuperá-la"
            )
        
        # Converte para modelo Task
        try:
            result = self._dict_to_task(task, user_id)
            return result
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao processar tarefa criada: {str(e)}"
            )

    def get_user_tasks(self, user_id: int) -> List[Task]:
        """Retorna todas as tarefas do usuário (criadas ou atribuídas)"""
        tasks = self.db.get_tasks_by_user(user_id)
        return [self._dict_to_task(task, user_id) for task in tasks]

    def get_task(self, task_id: int, user_id: int) -> Task:
        """Retorna uma tarefa específica"""
        task = self.db.get_task_by_id(task_id, user_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tarefa não encontrada"
            )
        return self._dict_to_task(task, user_id)

    def update_task(self, task_id: int, user_id: int, task_data: TaskUpdate) -> Task:
        """Atualiza uma tarefa"""
        # Verifica se a tarefa existe e pertence ao usuário
        task = self.db.get_task_by_id(task_id, user_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tarefa não encontrada"
            )

        # Valida status se fornecido
        valid_statuses = ["TO_DO", "IN_PROGRESS", "DONE"]
        if task_data.status and task_data.status not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status deve ser um de: {', '.join(valid_statuses)}"
            )
        
        # Valida progresso
        if task_data.progress is not None:
            if task_data.progress < 0 or task_data.progress > 100:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Progresso deve estar entre 0 e 100"
                )
            # Se progresso é 100, marca como DONE
            if task_data.progress == 100 and not task_data.status:
                task_data.status = "DONE"
        
        # Valida prioridade
        if task_data.priority and task_data.priority not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Prioridade deve ser: LOW, MEDIUM, HIGH ou CRITICAL"
            )

        # Atualiza a tarefa
        updated = self.db.update_task(
            task_id=task_id,
            user_id=user_id,
            title=task_data.title,
            description=task_data.description,
            status=task_data.status,
            progress=task_data.progress,
            priority=task_data.priority,
            due_date=task_data.due_date.isoformat() if task_data.due_date else None
        )

        if not updated:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nenhuma alteração realizada"
            )

        # Retorna a tarefa atualizada
        updated_task = self.db.get_task_by_id(task_id, user_id)
        return self._dict_to_task(updated_task, user_id)
    
    def assign_task(self, task_id: int, user_id: int, assign_data: TaskAssign) -> Task:
        """Atribui uma tarefa a usuários"""
        # Verifica se a tarefa existe e o usuário tem permissão
        task = self.db.get_task_by_id(task_id, user_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tarefa não encontrada"
            )
        
        # Só o criador pode atribuir
        if task["user_id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Apenas o criador da tarefa pode atribuir usuários"
            )
        
        # Atribui usuários
        self.db.assign_task_to_users(task_id, assign_data.user_ids)
        
        # Cria notificações
        task_title = task["title"]
        for assigned_user_id in assign_data.user_ids:
            if assigned_user_id != user_id:
                self.db.create_notification(
                    assigned_user_id,
                    f"Você foi atribuído à tarefa: {task_title}"
                )
        
        updated_task = self.db.get_task_by_id(task_id, user_id)
        return self._dict_to_task(updated_task, user_id)

    def delete_task(self, task_id: int, user_id: int) -> bool:
        """Exclui uma tarefa"""
        # Verifica se a tarefa existe e pertence ao usuário
        task = self.db.get_task_by_id(task_id, user_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tarefa não encontrada"
            )

        return self.db.delete_task(task_id, user_id)

    def _dict_to_task(self, task_dict: dict, current_user_id: int) -> Task:
        """Converte um dicionário em um objeto Task"""
        if not task_dict:
            raise ValueError("task_dict não pode ser None ou vazio")
        
        # Valida campos obrigatórios
        if "id" not in task_dict:
            raise ValueError("task_dict deve conter 'id'")
        if "title" not in task_dict:
            raise ValueError("task_dict deve conter 'title'")
        if "user_id" not in task_dict:
            raise ValueError("task_dict deve conter 'user_id'")
        
        # Converte a string de data para datetime se necessário
        created_at = task_dict.get("created_at")
        if created_at is None:
            created_at = datetime.now()
        elif isinstance(created_at, str):
            try:
                if "T" in created_at:
                    created_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                else:
                    created_at = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
            except (ValueError, AttributeError) as e:
                # Se falhar, usa datetime atual
                created_at = datetime.now()
        elif not isinstance(created_at, datetime):
            created_at = datetime.now()
        
        # Converte due_date se existir
        due_date = None
        due_date_raw = task_dict.get("due_date")
        if due_date_raw:
            if isinstance(due_date_raw, date):
                due_date = due_date_raw
            elif isinstance(due_date_raw, str):
                try:
                    due_date = date.fromisoformat(due_date_raw)
                except (ValueError, AttributeError):
                    due_date = None
        
        # Busca usuários atribuídos
        try:
            assigned_user_ids = self.db.get_assigned_users(task_dict["id"])
            if not isinstance(assigned_user_ids, list):
                assigned_user_ids = []
        except Exception:
            assigned_user_ids = []
        
        # Valida e normaliza campos
        task_id = int(task_dict["id"])
        title = str(task_dict["title"]).strip()
        description = str(task_dict.get("description", "")).strip()
        status = str(task_dict.get("status", "TO_DO"))
        progress = int(task_dict.get("progress", 0))
        priority = str(task_dict.get("priority", "MEDIUM"))
        user_id = int(task_dict["user_id"])
        
        return Task(
            id=task_id,
            title=title,
            description=description,
            status=status,
            progress=progress,
            priority=priority,
            due_date=due_date,
            created_at=created_at,
            user_id=user_id,
            assigned_user_ids=assigned_user_ids
        )

