from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta
from ..auth.jwt_handler import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from ..services.user_service import UserService
from ..storage.database import Database
from ..models.user import UserCreate, User

router = APIRouter(prefix="/auth", tags=["auth"])

# Dependência para obter o serviço de usuário
def get_user_service() -> UserService:
    db = Database()
    return UserService(db)


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, user_service: UserService = Depends(get_user_service)):
    """
    Registra um novo usuário
    
    - **email**: Email único do usuário
    - **password**: Senha com no mínimo 6 caracteres
    """
    try:
        user = user_service.create_user(user_data)
        return user
    except Exception as e:
        raise


@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    user_service: UserService = Depends(get_user_service)
):
    """
    Faz login e retorna um token JWT
    
    - **username**: Email do usuário
    - **password**: Senha do usuário
    
    Retorna um token de acesso que deve ser usado nas requisições autenticadas
    """
    user = user_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user["id"])}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

