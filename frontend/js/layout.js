/**
 * Componente de Layout
 * Renderiza sidebar e topbar em páginas protegidas
 */

const Layout = {
    renderSidebar() {
        return `
            <aside class="sidebar">
                <div class="sidebar-header">
                    <i class="fas fa-tasks"></i>
                    <h1>Task Manager</h1>
                </div>
                <nav class="sidebar-nav">
                    <a href="dashboard.html" class="nav-item">
                        <i class="fas fa-chart-line"></i>
                        <span>Dashboard</span>
                    </a>
                    <a href="tasks.html" class="nav-item">
                        <i class="fas fa-tasks"></i>
                        <span>Tasks</span>
                    </a>
                    <a href="people.html" class="nav-item">
                        <i class="fas fa-users"></i>
                        <span>People</span>
                    </a>
                    <a href="notifications.html" class="nav-item">
                        <i class="fas fa-bell"></i>
                        <span>Notifications</span>
                    </a>
                    <a href="settings.html" class="nav-item">
                        <i class="fas fa-cog"></i>
                        <span>Settings</span>
                    </a>
                </nav>
                <div class="sidebar-footer">
                    <div style="font-size: 12px; color: var(--text-muted); text-align: center;">
                        v1.0.0
                    </div>
                </div>
            </aside>
        `;
    },

    renderTopbar(pageTitle = 'Dashboard') {
        return `
            <div class="topbar">
                <div class="topbar-left">
                    <h2 class="page-title">${pageTitle}</h2>
                </div>
                <div class="topbar-right">
                    <button class="topbar-btn" id="notificationBtn">
                        <i class="fas fa-bell"></i>
                        <span class="topbar-badge hidden" id="notificationBadge">0</span>
                    </button>
                    <div class="user-menu">
                        <div class="user-avatar-small" id="userAvatar">U</div>
                        <span class="user-email" id="userEmail" style="font-size: 14px;">user@example.com</span>
                        <i class="fas fa-chevron-down" style="font-size: 12px;"></i>
                    </div>
                    <div class="user-menu-dropdown">
                        <a href="settings.html" class="dropdown-item">
                            <i class="fas fa-user"></i>
                            <span>Profile</span>
                        </a>
                        <a href="settings.html" class="dropdown-item">
                            <i class="fas fa-cog"></i>
                            <span>Settings</span>
                        </a>
                        <div class="dropdown-divider"></div>
                        <a href="#" class="dropdown-item" onclick="Navigation.logout(); return false;">
                            <i class="fas fa-sign-out-alt"></i>
                            <span>Logout</span>
                        </a>
                    </div>
                </div>
            </div>
        `;
    },

    renderLayout(pageTitle, content) {
        return `
            <div class="app-container">
                ${this.renderSidebar()}
                <div class="main-content">
                    ${this.renderTopbar(pageTitle)}
                    <div class="page-content">
                        ${content}
                    </div>
                </div>
            </div>
        `;
    },

    init(pageTitle) {
        // Adiciona layout base ao body
        const container = document.createElement('div');
        container.className = 'app-container';
        container.innerHTML = this.renderSidebar();
        
        const mainContent = document.createElement('div');
        mainContent.className = 'main-content';
        mainContent.innerHTML = this.renderTopbar(pageTitle);
        
        const pageContent = document.createElement('div');
        pageContent.className = 'page-content';
        
        // Move conteúdo existente para page-content
        const existingContent = document.body.innerHTML;
        pageContent.innerHTML = existingContent;
        
        // Reconstrói body
        document.body.innerHTML = '';
        document.body.appendChild(container);
        container.appendChild(mainContent);
        mainContent.appendChild(pageContent);
        
        // Inicializa navegação
        if (typeof Navigation !== 'undefined') {
            Navigation.init();
        }
    }
};

