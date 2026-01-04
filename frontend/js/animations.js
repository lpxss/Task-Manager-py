/**
 * Sistema de Animações e Interações
 * Adiciona efeitos visuais de clique e animações
 */

// Efeito ripple ao clicar em botões
document.addEventListener('DOMContentLoaded', () => {
    // Adiciona efeito ripple a todos os botões
    const buttons = document.querySelectorAll('.btn, .btn-icon, .nav-item, .card');
    
    buttons.forEach(button => {
        button.addEventListener('click', function(e) {
            const ripple = document.createElement('span');
            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;
            
            ripple.style.width = ripple.style.height = size + 'px';
            ripple.style.left = x + 'px';
            ripple.style.top = y + 'px';
            ripple.classList.add('ripple-effect');
            
            this.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });

    // Aplica animação rápida aos elementos principais
    document.querySelectorAll('.card, .tasks-table tbody tr').forEach(el => {
        el.style.animation = 'fadeInUp 0.2s ease-out';
    });
});

// Adiciona estilos inline para o efeito ripple
const style = document.createElement('style');
style.textContent = `
    .ripple-effect {
        position: absolute;
        border-radius: 50%;
        background: rgba(56, 189, 248, 0.4);
        transform: scale(0);
        animation: ripple-animation 0.4s ease-out;
        pointer-events: none;
    }
    
    @keyframes ripple-animation {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    .btn, .btn-icon, .card {
        position: relative;
        overflow: hidden;
    }
`;
document.head.appendChild(style);

