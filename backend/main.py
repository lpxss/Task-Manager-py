from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from app.routes import auth_routes, task_routes, notification_routes, user_routes, dashboard_routes, subtask_routes

# Cria a aplicação FastAPI
app = FastAPI(
    title="Task Manager API",
    description="API para gerenciamento de tarefas com autenticação JWT",
    version="1.0.0"
)

# Configuração de CORS para permitir requisições do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar domínios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registra as rotas da API
app.include_router(auth_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(task_routes.router)
app.include_router(subtask_routes.router)
app.include_router(notification_routes.router)
app.include_router(user_routes.router)

# Configuração para servir arquivos estáticos do frontend
# Obtém o diretório do backend e sobe um nível para acessar frontend
backend_dir = os.path.dirname(os.path.abspath(__file__))
frontend_dir = os.path.join(os.path.dirname(backend_dir), "frontend")

if os.path.exists(frontend_dir):
    # Monta a pasta frontend em /frontend para servir arquivos estáticos
    app.mount("/frontend", StaticFiles(directory=frontend_dir, html=True), name="frontend")


@app.get("/")
async def root():
    """Endpoint raiz da API"""
    return {
        "message": "Task Manager API",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

