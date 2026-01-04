import sqlite3
import os
from datetime import datetime
from typing import List, Optional, Dict, Any


class Database:
    def __init__(self, db_path: str = "task_manager.db"):
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        """Cria e retorna uma conexão com o banco de dados"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self):
        """Inicializa as tabelas do banco de dados"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Tabela de usuários
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Tabela de tarefas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                status TEXT DEFAULT 'TO_DO',
                progress INTEGER DEFAULT 0,
                priority TEXT DEFAULT 'MEDIUM',
                due_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        # Migração automática: adiciona colunas faltantes se a tabela já existir
        cursor.execute("PRAGMA table_info(tasks)")
        existing_columns = [row[1] for row in cursor.fetchall()]
        
        migration_needed = False
        if 'progress' not in existing_columns:
            try:
                cursor.execute("ALTER TABLE tasks ADD COLUMN progress INTEGER DEFAULT 0")
                migration_needed = True
            except sqlite3.OperationalError:
                pass  # Coluna já existe ou erro
        
        if 'priority' not in existing_columns:
            try:
                cursor.execute("ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'MEDIUM'")
                migration_needed = True
            except sqlite3.OperationalError:
                pass  # Coluna já existe ou erro
        
        if 'due_date' not in existing_columns:
            try:
                cursor.execute("ALTER TABLE tasks ADD COLUMN due_date DATE")
                migration_needed = True
            except sqlite3.OperationalError:
                pass  # Coluna já existe ou erro
        
        # Tabela de atribuições de tarefas (many-to-many)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS task_assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE(task_id, user_id)
            )
        """)

        # Tabela de notificações
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                read INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # Tabela de subtasks (mini tarefas dentro de uma tarefa principal)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS subtasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                status TEXT DEFAULT 'TO_DO',
                priority TEXT DEFAULT 'MEDIUM',
                due_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
            )
        """)

        # Índices para melhor performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_task_assignments_task_id ON task_assignments(task_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_task_assignments_user_id ON task_assignments(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_notifications_read ON notifications(read)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_subtasks_task_id ON subtasks(task_id)")

        # Commit final (inclui migrações se foram executadas)
        conn.commit()
        conn.close()

    # Métodos para usuários
    def create_user(self, email: str, password_hash: str) -> int:
        """
        Cria um novo usuário e retorna o ID
        
        Args:
            email: Email do usuário (será normalizado para lowercase)
            password_hash: Hash da senha do usuário
        
        Returns:
            ID do usuário criado
        
        Raises:
            ValueError: Se o email já estiver em uso
        """
        # Normaliza o email para lowercase antes de salvar
        email_normalized = email.lower().strip()
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                (email_normalized, password_hash)
            )
            conn.commit()
            user_id = cursor.lastrowid
            return user_id
        except sqlite3.IntegrityError as e:
            conn.rollback()
            raise ValueError("Email já está em uso")
        finally:
            conn.close()

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Busca um usuário por email
        
        Args:
            email: Email do usuário (deve ser normalizado antes de chamar esta função)
        
        Returns:
            Dicionário com os dados do usuário ou None se não encontrar
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        # Comparação direta pois o email já deve estar normalizado
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Busca um usuário por ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, email, created_at FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

    # Métodos para tarefas
    def create_task(self, user_id: int, title: str, description: str = "", 
                    status: str = "TO_DO", progress: int = 0, priority: str = "MEDIUM", 
                    due_date: Optional[str] = None) -> int:
        """Cria uma nova tarefa e retorna o ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, description, status, progress, priority, due_date, user_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (title, description, status, progress, priority, due_date, user_id)
        )
        conn.commit()
        task_id = cursor.lastrowid
        conn.close()
        return task_id

    def get_tasks_by_user(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Busca todas as tarefas de um usuário (criadas por ele ou atribuídas a ele)
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DISTINCT t.* FROM tasks t
            LEFT JOIN task_assignments ta ON t.id = ta.task_id
            WHERE t.user_id = ? OR ta.user_id = ?
            ORDER BY t.created_at DESC
        """, (user_id, user_id))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_task_by_id(self, task_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Busca uma tarefa por ID (apenas se o usuário for criador ou atribuído)
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DISTINCT t.* FROM tasks t
            LEFT JOIN task_assignments ta ON t.id = ta.task_id
            WHERE t.id = ? AND (t.user_id = ? OR ta.user_id = ?)
        """, (task_id, user_id, user_id))
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

    def update_task(self, task_id: int, user_id: int, title: Optional[str] = None,
                    description: Optional[str] = None, status: Optional[str] = None,
                    progress: Optional[int] = None, priority: Optional[str] = None,
                    due_date: Optional[str] = None) -> bool:
        """Atualiza uma tarefa"""
        conn = self.get_connection()
        cursor = conn.cursor()

        updates = []
        values = []

        if title is not None:
            updates.append("title = ?")
            values.append(title)
        if description is not None:
            updates.append("description = ?")
            values.append(description)
        if status is not None:
            updates.append("status = ?")
            values.append(status)
        if progress is not None:
            updates.append("progress = ?")
            values.append(progress)
        if priority is not None:
            updates.append("priority = ?")
            values.append(priority)
        if due_date is not None:
            updates.append("due_date = ?")
            values.append(due_date)

        if not updates:
            conn.close()
            return False

        # Verifica se o usuário tem permissão (criador ou atribuído)
        cursor.execute("""
            SELECT 1 FROM tasks t
            LEFT JOIN task_assignments ta ON t.id = ta.task_id
            WHERE t.id = ? AND (t.user_id = ? OR ta.user_id = ?)
            LIMIT 1
        """, (task_id, user_id, user_id))
        if not cursor.fetchone():
            conn.close()
            return False

        values.append(task_id)
        query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, values)
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0

    def delete_task(self, task_id: int, user_id: int) -> bool:
        """Exclui uma tarefa (apenas o criador pode excluir)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0

    # Métodos para atribuições de tarefas
    def assign_task_to_users(self, task_id: int, user_ids: List[int]) -> bool:
        """Atribui uma tarefa a uma lista de usuários"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            # Remove atribuições existentes
            cursor.execute("DELETE FROM task_assignments WHERE task_id = ?", (task_id,))
            # Adiciona novas atribuições
            for user_id in user_ids:
                cursor.execute(
                    "INSERT OR IGNORE INTO task_assignments (task_id, user_id) VALUES (?, ?)",
                    (task_id, user_id)
                )
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            return False
        finally:
            conn.close()

    def get_assigned_users(self, task_id: int) -> List[int]:
        """Retorna lista de IDs de usuários atribuídos a uma tarefa"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT user_id FROM task_assignments WHERE task_id = ?", (task_id,))
            rows = cursor.fetchall()
            conn.close()
            # Garante que retorna uma lista de inteiros
            user_ids = []
            for row in rows:
                try:
                    user_ids.append(int(row['user_id']))
                except (ValueError, KeyError, TypeError):
                    continue  # Ignora valores inválidos
            return user_ids
        except Exception:
            # Em caso de erro, retorna lista vazia
            return []

    def get_all_users(self) -> List[Dict[str, Any]]:
        """Retorna lista de todos os usuários"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, email FROM users ORDER BY email")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    # Métodos para notificações
    def create_notification(self, user_id: int, message: str) -> int:
        """Cria uma notificação e retorna o ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO notifications (user_id, message) VALUES (?, ?)",
            (user_id, message)
        )
        conn.commit()
        notification_id = cursor.lastrowid
        conn.close()
        return notification_id

    def get_notifications_by_user(self, user_id: int, unread_only: bool = False) -> List[Dict[str, Any]]:
        """Busca notificações de um usuário"""
        conn = self.get_connection()
        cursor = conn.cursor()
        if unread_only:
            cursor.execute(
                "SELECT * FROM notifications WHERE user_id = ? AND read = 0 ORDER BY created_at DESC",
                (user_id,)
            )
        else:
            cursor.execute(
                "SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC",
                (user_id,)
            )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def mark_notification_read(self, notification_id: int, user_id: int) -> bool:
        """Marca uma notificação como lida"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE notifications SET read = 1 WHERE id = ? AND user_id = ?",
            (notification_id, user_id)
        )
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0

    def get_unread_notification_count(self, user_id: int) -> int:
        """Retorna contagem de notificações não lidas"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) as count FROM notifications WHERE user_id = ? AND read = 0",
            (user_id,)
        )
        row = cursor.fetchone()
        conn.close()
        return row['count'] if row else 0

    # Métodos para subtasks
    def create_subtask(self, task_id: int, title: str, description: str = "",
                      status: str = "TO_DO", priority: str = "MEDIUM",
                      due_date: Optional[str] = None) -> int:
        """Cria uma nova subtask e retorna o ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO subtasks (task_id, title, description, status, priority, due_date) VALUES (?, ?, ?, ?, ?, ?)",
            (task_id, title, description, status, priority, due_date)
        )
        conn.commit()
        subtask_id = cursor.lastrowid
        conn.close()
        return subtask_id

    def get_subtasks_by_task_id(self, task_id: int) -> List[Dict[str, Any]]:
        """Busca todas as subtasks de uma task"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM subtasks WHERE task_id = ? ORDER BY created_at ASC",
            (task_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_subtask_by_id(self, subtask_id: int, task_id: int) -> Optional[Dict[str, Any]]:
        """Busca uma subtask por ID (garantindo que pertence à task)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM subtasks WHERE id = ? AND task_id = ?",
            (subtask_id, task_id)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

    def update_subtask(self, subtask_id: int, task_id: int, title: Optional[str] = None,
                      description: Optional[str] = None, status: Optional[str] = None,
                      priority: Optional[str] = None, due_date: Optional[str] = None) -> bool:
        """Atualiza uma subtask"""
        conn = self.get_connection()
        cursor = conn.cursor()

        updates = []
        values = []

        if title is not None:
            updates.append("title = ?")
            values.append(title)
        if description is not None:
            updates.append("description = ?")
            values.append(description)
        if status is not None:
            updates.append("status = ?")
            values.append(status)
        if priority is not None:
            updates.append("priority = ?")
            values.append(priority)
        if due_date is not None:
            updates.append("due_date = ?")
            values.append(due_date)

        if not updates:
            conn.close()
            return False

        values.extend([subtask_id, task_id])
        cursor.execute(
            f"UPDATE subtasks SET {', '.join(updates)} WHERE id = ? AND task_id = ?",
            values
        )
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0

    def delete_subtask(self, subtask_id: int, task_id: int) -> bool:
        """Exclui uma subtask"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM subtasks WHERE id = ? AND task_id = ?",
            (subtask_id, task_id)
        )
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0

