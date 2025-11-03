from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sua_chave_secreta_aqui_altere_em_producao'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    senha = db.Column(db.String(200), nullable=False)
    curso = db.Column(db.String(100))

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        flash('Você já está logado!', 'info')
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']
        
        usuario = Usuario.query.filter_by(email=email).first()
        
        if usuario and check_password_hash(usuario.senha, senha):
            session['user_id'] = usuario.id
            session['user_nome'] = usuario.nome
            session['user_email'] = usuario.email
            session['user_curso'] = usuario.curso
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('home'))
        else:
            flash('E-mail ou senha incorretos! Tente novamente.', 'danger')
    
    return render_template('login.html')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if 'user_id' in session:
        flash('Você já está logado!', 'info')
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']
        curso = request.form.get('curso', '').strip()

        if len(senha) < 6:
            flash('A senha deve ter pelo menos 6 caracteres!', 'danger')
            return render_template('cadastro.html', nome=nome, email=email, curso=curso)
        
        usuario_existente = Usuario.query.filter_by(email=email).first()
        if usuario_existente:
            flash('Este e-mail já está cadastrado! Tente outro.', 'danger')
            return render_template('cadastro.html', nome=nome, email=email, curso=curso)
        
        novo_usuario = Usuario(
            nome=nome,
            email=email,
            senha=generate_password_hash(senha),
            curso=curso if curso else None
        )
        
        try:
            db.session.add(novo_usuario)
            db.session.commit()
            flash('Cadastro realizado com sucesso! Faça login para continuar.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Erro ao cadastrar usuário! Tente novamente.', 'danger')
    
    return render_template('cadastro.html')

@app.route('/home')
def home():
    if 'user_id' not in session:
        flash('Faça login para acessar esta página!', 'warning')
        return redirect(url_for('login'))
    
    user = {
        'nome': session.get('user_nome'),
        'email': session.get('user_email'),
        'curso': session.get('user_curso')
    }
    
    return render_template('home.html', user=user)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logout realizado com sucesso! Volte sempre!', 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)