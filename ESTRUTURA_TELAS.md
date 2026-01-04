# 📋 Estrutura de Telas - Task Manager Multi-Tela

## ✅ CONCLUÍDO

1. ✅ **Layout Base** (`layout.css`)
   - Sidebar lateral fixa
   - Topbar superior
   - Sistema de navegação
   - Nova paleta de cores (roxo/laranja/ciano)

2. ✅ **Dashboard** (`dashboard.html`)
   - Cards de estatísticas
   - Gráfico de progresso
   - Quick actions
   - Endpoint backend `/dashboard/stats`

3. ✅ **Login** (atualizado)
   - Redireciona para dashboard após login

4. ✅ **Navegação** (`navigation.js`)
   - Sistema de roteamento
   - Menu de usuário
   - Badge de notificações

## 🚧 PENDENTE (Próximos Passos)

### Telas que precisam ser criadas:

1. **tasks.html** - Atualizar para usar layout base
2. **task-details.html** - Tela de detalhes da tarefa
3. **people.html** - Lista de usuários/team
4. **notifications.html** - Tela dedicada de notificações
5. **settings.html** - Configurações do usuário

### Estrutura de cada tela:

Todas as telas protegidas devem ter:
```html
<div class="app-container">
  <aside class="sidebar">...</aside>
  <div class="main-content">
    <div class="topbar">...</div>
    <div class="page-content">
      <!-- Conteúdo específico da tela -->
    </div>
  </div>
</div>
```

### CSS necessário:

- `layout.css` ✅ (já criado)
- `style-dark.css` ✅ (atualizado com nova paleta)
- Componentes específicos por tela

### JavaScript necessário:

- `navigation.js` ✅ (já criado)
- `api.js` ✅ (já tem DashboardAPI)
- Scripts específicos por tela

## 📝 Notas

- Todas as telas devem verificar autenticação (`requireAuth()`)
- Sidebar deve ter item ativo baseado na página atual
- Topbar deve ter badge de notificações funcional
- Menu de usuário deve funcionar em todas as telas

