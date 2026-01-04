from typing import Optional
from fastapi import HTTPException, status
from ..storage.database import Database
from ..auth.security import hash_password, verify_password
from ..models.user import User, UserCreate


class UserService:
    def __init__(self, db: Database):
        self.db = db

    def create_user(self, user_data: UserCreate) -> User:
        """Cria um novo usuário"""
        # Validação de senha
        if len(user_data.password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Senha deve ter no mínimo 6 caracteres"
            )

        # Normaliza o email para lowercase antes de verificar e salvar
        email_normalized = user_data.email.lower().strip()
        
        # Verifica se o email já existe (compara com email normalizado)
        existing_user = self.db.get_user_by_email(email_normalized)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email já está em uso"
            )

        # Hash da senha
        password_hash = hash_password(user_data.password)

        # Cria o usuário (com email já normalizado)
        try:
            user_id = self.db.create_user(email_normalized, password_hash)
            user = self.db.get_user_by_id(user_id)
            return User(id=user["id"], email=user["email"])
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise

    def authenticate_user(self, email: str, password: str) -> Optional[dict]:
        """
        Autentica um usuário e retorna seus dados
        
        Args:
            email: Email do usuário (será normalizado)
            password: Senha em texto plano
        
        Returns:
            Dicionário com id e email do usuário, ou None se credenciais inválidas
        """
        # Normaliza o email para garantir comparação correta
        email_normalized = email.lower().strip()
        user = self.db.get_user_by_email(email_normalized)
        if not user:
            return None

        if not verify_password(password, user["password_hash"]):
            return None

        return {"id": user["id"], "email": user["email"]}

