from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sua_chave_secreta_aqui_altere_em_producao'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///usuarios.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=30)

db = SQLAlchemy(app)

# Modelo do Usuário
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    senha = db.Column(db.String(200), nullable=False)
    curso = db.Column(db.String(100), nullable=False)
    cidade = db.Column(db.String(100), nullable=False)
    data_criacao = db.Column(db.DateTime, server_default=db.func.now())

# Rotas
@app.route('/')
def index():
    if 'usuario_id' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'usuario_id' in session:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        try:
            data = request.get_json() if request.is_json else request.form
            email = data.get('email')
            senha = data.get('senha')
            
            if not email or not senha:
                return jsonify({'success': False, 'message': 'E-mail e senha são obrigatórios!'}), 400
            
            usuario = Usuario.query.filter_by(email=email).first()
            
            if usuario and check_password_hash(usuario.senha, senha):
                session['usuario_id'] = usuario.id
                session['usuario_nome'] = usuario.nome
                session.permanent = True
                
                if request.is_json:
                    return jsonify({
                        'success': True, 
                        'message': 'Login realizado com sucesso!',
                        'usuario': {
                            'nome': usuario.nome,
                            'email': usuario.email
                        }
                    })
                else:
                    flash('Login realizado com sucesso!', 'success')
                    return redirect(url_for('home'))
            else:
                message = 'E-mail ou senha incorretos!'
                if request.is_json:
                    return jsonify({'success': False, 'message': message}), 401
                else:
                    flash(message, 'danger')
                    
        except Exception as e:
            error_message = 'Erro interno do servidor'
            if request.is_json:
                return jsonify({'success': False, 'message': error_message}), 500
            else:
                flash(error_message, 'danger')
    
    return render_template('login.html')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if 'usuario_id' in session:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        try:
            data = request.get_json() if request.is_json else request.form
            nome = data.get('nome')
            email = data.get('email')
            senha = data.get('senha')
            curso = data.get('curso')
            cidade = data.get('cidade')
            
            # Validações
            if not all([nome, email, senha, curso, cidade]):
                message = 'Todos os campos são obrigatórios!'
                if request.is_json:
                    return jsonify({'success': False, 'message': message}), 400
                else:
                    flash(message, 'danger')
                    return render_template('cadastro.html')
            
            if len(senha) < 6:
                message = 'A senha deve ter pelo menos 6 caracteres!'
                if request.is_json:
                    return jsonify({'success': False, 'message': message}), 400
                else:
                    flash(message, 'danger')
                    return render_template('cadastro.html')
            
            # Verificar se o email já existe
            usuario_existente = Usuario.query.filter_by(email=email).first()
            if usuario_existente:
                message = 'Este e-mail já está cadastrado!'
                if request.is_json:
                    return jsonify({'success': False, 'message': message}), 409
                else:
                    flash(message, 'danger')
                    return render_template('cadastro.html')
            
            # Criar novo usuário
            novo_usuario = Usuario(
                nome=nome,
                email=email,
                senha=generate_password_hash(senha),
                curso=curso,
                cidade=cidade
            )
            
            db.session.add(novo_usuario)
            db.session.commit()
            
            message = 'Cadastro realizado com sucesso! Faça login para continuar.'
            if request.is_json:
                return jsonify({'success': True, 'message': message})
            else:
                flash(message, 'success')
                return redirect(url_for('login'))
                
        except Exception as e:
            db.session.rollback()
            message = 'Erro ao realizar cadastro!'
            if request.is_json:
                return jsonify({'success': False, 'message': message}), 500
            else:
                flash(message, 'danger')
    
    return render_template('cadastro.html')

@app.route('/home')
def home():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    
    usuario = Usuario.query.get(session['usuario_id'])
    if not usuario:
        session.clear()
        return redirect(url_for('login'))
        
    return render_template('home.html', usuario=usuario)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logout realizado com sucesso!', 'info')
    return redirect(url_for('login'))

@app.route('/api/usuario')
def api_usuario():
    if 'usuario_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    usuario = Usuario.query.get(session['usuario_id'])
    if usuario:
        return jsonify({
            'id': usuario.id,
            'nome': usuario.nome,
            'email': usuario.email,
            'curso': usuario.curso,
            'cidade': usuario.cidade
        })
    return jsonify({'error': 'Usuário não encontrado'}), 404

# Criar banco de dados
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)