# 📋 Task Manager

Sistema completo de gerenciamento de tarefas com autenticação JWT, desenvolvido com FastAPI (backend) e JavaScript puro (frontend).

## 🎯 Funcionalidades

- ✅ Autenticação de usuários (registro e login)
- ✅ Gerenciamento de tarefas (CRUD completo)
- ✅ Marcar tarefas como concluídas/pendentes
- ✅ Interface moderna e responsiva
- ✅ Proteção de rotas com JWT
- ✅ Cada usuário vê apenas suas próprias tarefas

## 🛠️ Tecnologias

### Backend
- Python 3
- FastAPI
- JWT (python-jose)
- Bcrypt (passlib) para hash de senhas
- SQLite para persistência

### Frontend
- HTML5
- CSS3
- JavaScript puro (Fetch API)
- Sem frameworks

## 📁 Estrutura do Projeto

```
task_manager/
│
├── backend/
│   ├── app/
│   │   ├── models/          # Modelos Pydantic
│   │   │   ├── user.py
│   │   │   └── task.py
│   │   ├── routes/          # Rotas da API
│   │   │   ├── auth_routes.py
│   │   │   └── task_routes.py
│   │   ├── services/        # Lógica de negócio
│   │   │   ├── user_service.py
│   │   │   └── task_service.py
│   │   ├── auth/            # Autenticação JWT
│   │   │   ├── jwt_handler.py
│   │   │   └── security.py
│   │   └── storage/         # Persistência
│   │       └── database.py
│   ├── main.py              # Arquivo principal
│   └── requirements.txt     # Dependências
│
├── frontend/
│   ├── login.html
│   ├── register.html
│   ├── tasks.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── api.js
│
└── README.md
```

## 🚀 Como Executar

### Pré-requisitos

- Python 3.8 ou superior
- Navegador web moderno

### Backend

1. **Navegue até a pasta backend:**
   ```bash
   cd backend
   ```

2. **Crie um ambiente virtual (recomendado):**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute o servidor:**
   ```bash
   python main.py
   ```

   Ou usando uvicorn diretamente:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **O servidor estará rodando em:**
   ```
   http://localhost:8000
   ```

6. **Documentação interativa da API:**
   ```
   http://localhost:8000/docs
   ```

### Frontend

1. **Abra o arquivo `frontend/login.html` no navegador**

   Você pode usar:
   - Abrir diretamente no navegador (duplo clique)
   - Ou usar um servidor HTTP simples:

   **Python 3:**
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   Acesse: `http://localhost:8080/login.html`

   **Node.js (http-server):**
   ```bash
   npx http-server frontend -p 8080
   ```
   Acesse: `http://localhost:8080/login.html`

## 📡 Endpoints da API

### Autenticação

- `POST /auth/register` - Registra um novo usuário
  ```json
  {
    "email": "usuario@example.com",
    "password": "senha123"
  }
  ```

- `POST /auth/login` - Faz login e retorna token JWT
  ```
  Form data:
  username: usuario@example.com
  password: senha123
  ```
  
  Resposta:
  ```json
  {
    "access_token": "eyJ...",
    "token_type": "bearer"
  }
  ```

### Tarefas (Requer autenticação)

Todas as rotas de tarefas requerem o header:
```
Authorization: Bearer TOKEN_JWT
```

- `GET /tasks` - Lista todas as tarefas do usuário
- `POST /tasks` - Cria uma nova tarefa
  ```json
  {
    "title": "Título da tarefa",
    "description": "Descrição (opcional)"
  }
  ```

- `PUT /tasks/{id}` - Atualiza uma tarefa
  ```json
  {
    "title": "Novo título (opcional)",
    "description": "Nova descrição (opcional)",
    "status": "CONCLUIDA" ou "PENDENTE"
  }
  ```

- `DELETE /tasks/{id}` - Exclui uma tarefa

## 🔐 Segurança

- Senhas são armazenadas com hash bcrypt
- Tokens JWT com expiração de 30 minutos
- Validação de email e senha (mínimo 6 caracteres)
- Cada usuário só pode acessar suas próprias tarefas
- Tokens devem ser enviados no header `Authorization: Bearer TOKEN`

## 📝 Regras de Negócio

1. **Usuários:**
   - Email deve ser único
   - Senha deve ter no mínimo 6 caracteres

2. **Tarefas:**
   - Status pode ser `PENDENTE` ou `CONCLUIDA`
   - Título é obrigatório
   - Descrição é opcional
   - Cada tarefa pertence a um único usuário

## 🐛 Troubleshooting

### Erro de CORS

Se você estiver usando um servidor HTTP local para o frontend em uma porta diferente (ex: 8080), certifique-se de que o backend está configurado para aceitar requisições dessa origem. O código atual permite todas as origens (`allow_origins=["*"]`).

### Token expirado

Se o token expirar (após 30 minutos), você será redirecionado para a página de login. Basta fazer login novamente.

### Banco de dados

O banco de dados SQLite é criado automaticamente na primeira execução do backend. O arquivo `task_manager.db` será criado na pasta `backend/`.

## 🎨 Personalização

### Alterar porta do backend

Edite `backend/main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8000)  # Altere a porta aqui
```

E atualize `frontend/js/api.js`:
```javascript
const API_BASE_URL = 'http://localhost:8000';  // Altere aqui também
```

### Alterar tempo de expiração do token

Edite `backend/app/auth/jwt_handler.py`:
```python
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # Altere aqui
```

## 📄 Licença

Este projeto foi desenvolvido como projeto educacional.

## 👨‍💻 Desenvolvido com

- FastAPI
- SQLite
- JavaScript Vanilla
- CSS3 com Gradientes Modernos

---

**Desenvolvido seguindo boas práticas de desenvolvimento web moderno!** 🚀

