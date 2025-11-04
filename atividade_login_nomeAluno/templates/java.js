// Funções para login e cadastro com AJAX
class AuthManager {
    constructor() {
        this.initEventListeners();
    }

    initEventListeners() {
        // Login form
        const loginForm = document.getElementById('loginForm');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }

        // Cadastro form
        const cadastroForm = document.getElementById('cadastroForm');
        if (cadastroForm) {
            cadastroForm.addEventListener('submit', (e) => this.handleCadastro(e));
        }

        // Logout button
        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', (e) => this.handleLogout(e));
        }
    }

    async handleLogin(e) {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        const data = {
            email: formData.get('email'),
            senha: formData.get('senha')
        };

        await this.submitForm('/login', data, 'Login realizado com sucesso!');
    }

    async handleCadastro(e) {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        const data = {
            nome: formData.get('nome'),
            email: formData.get('email'),
            senha: formData.get('senha'),
            curso: formData.get('curso'),
            cidade: formData.get('cidade')
        };

        // Validação adicional
        if (data.senha.length < 6) {
            this.showAlert('A senha deve ter pelo menos 6 caracteres!', 'danger');
            return;
        }

        await this.submitForm('/cadastro', data, 'Cadastro realizado com sucesso!');
    }

    async submitForm(url, data, successMessage) {
        const submitBtn = document.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        
        try {
            // Mostrar loading
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Processando...';
            submitBtn.disabled = true;

            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (result.success) {
                this.showAlert(successMessage, 'success');
                
                // Redirecionar após sucesso
                setTimeout(() => {
                    if (url === '/login') {
                        window.location.href = '/home';
                    } else {
                        window.location.href = '/login';
                    }
                }, 1500);
            } else {
                this.showAlert(result.message, 'danger');
            }

        } catch (error) {
            console.error('Erro:', error);
            this.showAlert('Erro de conexão! Tente novamente.', 'danger');
        } finally {
            // Restaurar botão
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        }
    }

    showAlert(message, type) {
        // Remover alertas anteriores
        const existingAlerts = document.querySelectorAll('.alert-dismissible');
        existingAlerts.forEach(alert => alert.remove());

        // Criar novo alerta
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show mt-3`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        // Inserir após o formulário
        const form = document.querySelector('form');
        form.parentNode.insertBefore(alertDiv, form.nextSibling);

        // Auto-remover após 5 segundos
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }

    handleLogout(e) {
        e.preventDefault();
        if (confirm('Deseja realmente sair?')) {
            window.location.href = '/logout';
        }
    }
}

// Inicializar quando o DOM estiver carregado
document.addEventListener('DOMContentLoaded', function() {
    new AuthManager();
    
    // Adicionar validação em tempo real
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('input', function(e) {
            const input = e.target;
            if (input.value.trim() !== '') {
                input.classList.remove('is-invalid');
                input.classList.add('is-valid');
            } else {
                input.classList.remove('is-valid');
            }
        });
    });
});