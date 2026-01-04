// Configuração da API
const API_BASE_URL = 'http://localhost:8000';

// Funções auxiliares para trabalhar com tokens
const TokenManager = {
    getToken() {
        return localStorage.getItem('token');
    },
    
    setToken(token) {
        localStorage.setItem('token', token);
    },
    
    removeToken() {
        localStorage.removeItem('token');
    },
    
    hasToken() {
        return !!this.getToken();
    }
};

// Função para fazer requisições HTTP
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const token = TokenManager.getToken();
    
    // #region agent log
    fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:24',message:'apiRequest entry',data:{endpoint,url,hasToken:!!token},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{});
    // #endregion
    
    // Configuração padrão dos headers
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    // Adiciona token de autenticação se existir
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    const config = {
        ...options,
        headers
    };
    
    // #region agent log
    fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:44',message:'before fetch',data:{url,method:options.method||'GET'},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{});
    // #endregion
    
    try {
        const response = await fetch(url, config);
        
        // #region agent log
        fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:49',message:'after fetch',data:{status:response.status,statusText:response.statusText,ok:response.ok,contentType:response.headers.get('content-type')},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{});
        // #endregion
        
        const data = await response.json().catch((jsonError) => {
            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:52',message:'json parse error',data:{error:jsonError.message,status:response.status},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'D'})}).catch(()=>{});
            // #endregion
            return {};
        });
        
        // #region agent log
        fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:56',message:'response data parsed',data:{hasData:!!data,status:response.status},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{});
        // #endregion
        
        if (!response.ok) {
            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:60',message:'response not ok',data:{status:response.status,detail:data.detail},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'D'})}).catch(()=>{});
            // #endregion
            throw new Error(data.detail || `Erro ${response.status}: ${response.statusText}`);
        }
        
        // #region agent log
        fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:66',message:'apiRequest success',data:{endpoint},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{});
        // #endregion
        
        return data;
    } catch (error) {
        // #region agent log
        fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:70',message:'apiRequest error',data:{error:error.message,errorType:error.name,stack:error.stack?.substring(0,200)},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{});
        // #endregion
        throw error;
    }
}

// API de Autenticação
const AuthAPI = {
    async register(email, password) {
        // #region agent log
        fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:75',message:'register entry',data:{email,passwordLength:password.length},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{});
        // #endregion
        try {
            const data = await apiRequest('/auth/register', {
                method: 'POST',
                body: JSON.stringify({ email, password })
            });
            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:82',message:'register success',data:{email},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{});
            // #endregion
            return data;
        } catch (error) {
            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:87',message:'register error',data:{error:error.message,email},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'B'})}).catch(()=>{});
            // #endregion
            throw error;
        }
    },
    
    async login(email, password) {
        // #region agent log
        fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:93',message:'login entry',data:{email},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'C'})}).catch(()=>{});
        // #endregion
        // O endpoint de login usa form-data, não JSON
        const formData = new URLSearchParams();
        formData.append('username', email);
        formData.append('password', password);
        
        // #region agent log
        fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:99',message:'login before fetch',data:{url:`${API_BASE_URL}/auth/login`},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{});
        // #endregion
        
        try {
            const response = await fetch(`${API_BASE_URL}/auth/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: formData
            });
            
            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:112',message:'login after fetch',data:{status:response.status,ok:response.ok,contentType:response.headers.get('content-type')},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{});
            // #endregion
            
            const data = await response.json().catch((jsonError) => {
                // #region agent log
                fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:116',message:'login json parse error',data:{error:jsonError.message,status:response.status},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'C'})}).catch(()=>{});
                // #endregion
                throw new Error('Resposta inválida do servidor');
            });
            
            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:121',message:'login response parsed',data:{hasToken:!!data.access_token,status:response.status},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'C'})}).catch(()=>{});
            // #endregion
            
            if (!response.ok) {
                // #region agent log
                fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:125',message:'login not ok',data:{status:response.status,detail:data.detail},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'C'})}).catch(()=>{});
                // #endregion
                throw new Error(data.detail || `Erro ${response.status}: ${response.statusText}`);
            }
            
            // Salva o token
            if (data.access_token) {
                TokenManager.setToken(data.access_token);
                // #region agent log
                fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:133',message:'login token saved',data:{hasToken:true},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'C'})}).catch(()=>{});
                // #endregion
            }
            
            return data;
        } catch (error) {
            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/7d8bc577-ca75-46a4-b2be-f299588ef68d',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'api.js:138',message:'login error',data:{error:error.message,errorType:error.name},timestamp:Date.now(),sessionId:'debug-session',runId:'run1',hypothesisId:'A'})}).catch(()=>{});
            // #endregion
            throw error;
        }
    },
    
    logout() {
        TokenManager.removeToken();
        window.location.href = 'login.html';
    }
};

// API de Tarefas
const TaskAPI = {
    async getAll() {
        return await apiRequest('/tasks', {
            method: 'GET'
        });
    },
    
    async create(taskData) {
        return await apiRequest('/tasks', {
            method: 'POST',
            body: JSON.stringify(taskData)
        });
    },
    
    async update(taskId, updates) {
        return await apiRequest(`/tasks/${taskId}`, {
            method: 'PUT',
            body: JSON.stringify(updates)
        });
    },
    
    async delete(taskId) {
        return await apiRequest(`/tasks/${taskId}`, {
            method: 'DELETE'
        });
    },
    
    async assign(taskId, userIds) {
        return await apiRequest(`/tasks/${taskId}/assign`, {
            method: 'POST',
            body: JSON.stringify({ user_ids: userIds })
        });
    }
};

// API de Notificações
const NotificationAPI = {
    async getAll(unreadOnly = false) {
        const url = unreadOnly ? '/notifications?unread_only=true' : '/notifications';
        return await apiRequest(url, {
            method: 'GET'
        });
    },
    
    async getUnreadCount() {
        const data = await apiRequest('/notifications/count', {
            method: 'GET'
        });
        return data.count || 0;
    },
    
    async markAsRead(notificationId) {
        return await apiRequest(`/notifications/read/${notificationId}`, {
            method: 'POST'
        });
    }
};

// API de Usuários
const UserAPI = {
    async getAll() {
        return await apiRequest('/users', {
            method: 'GET'
        });
    }
};

// API de Dashboard
const DashboardAPI = {
    async getStats() {
        return await apiRequest('/dashboard/stats', {
            method: 'GET'
        });
    }
};

// API de Subtasks
const SubtaskAPI = {
    async getAll(taskId) {
        return await apiRequest(`/tasks/${taskId}/subtasks`, {
            method: 'GET'
        });
    },
    
    async create(taskId, subtaskData) {
        return await apiRequest(`/tasks/${taskId}/subtasks`, {
            method: 'POST',
            body: JSON.stringify(subtaskData)
        });
    },
    
    async update(taskId, subtaskId, updates) {
        return await apiRequest(`/tasks/${taskId}/subtasks/${subtaskId}`, {
            method: 'PUT',
            body: JSON.stringify(updates)
        });
    },
    
    async delete(taskId, subtaskId) {
        return await apiRequest(`/tasks/${taskId}/subtasks/${subtaskId}`, {
            method: 'DELETE'
        });
    }
};

// Função para verificar autenticação e redirecionar se necessário
function requireAuth() {
    if (!TokenManager.hasToken()) {
        window.location.href = 'login.html';
        return false;
    }
    return true;
}

// Função para redirecionar se já estiver autenticado
function redirectIfAuthenticated() {
    if (TokenManager.hasToken()) {
        window.location.href = 'dashboard.html';
        return true;
    }
    return false;
}

