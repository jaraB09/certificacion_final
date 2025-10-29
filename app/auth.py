from flask import Blueprint, render_template, request, flash, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, login_required, logout_user, current_user
from .models import User
from . import db

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user:
            if check_password_hash(user.password, password):
                flash('¡Inicio de sesión exitoso!', category='success')
                login_user(user, remember=True)
                return redirect(url_for('views.home'))
            else:
                flash('Contraseña incorrecta.', category='error')
        else:
            flash('El correo no existe.', category='error')
    
    return render_template("login.html", user=current_user)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')
        
        user = User.query.filter_by(email=email).first()
        
        if user:
            flash('El correo ya existe.', category='error')
        elif len(email) < 4:
            flash('El correo debe tener más de 3 caracteres.', category='error')
        elif len(nombre) < 2:
            flash('El nombre debe tener más de 1 caracter.', category='error')
        elif len(apellido) < 2:
            flash('El apellido debe tener más de 1 caracter.', category='error')
        elif password1 != password2:
            flash('Las contraseñas no coinciden.', category='error')
        elif len(password1) < 7:
            flash('La contraseña debe tener al menos 7 caracteres.', category='error')
        else:
            new_user = User(email=email, nombre=nombre, apellido=apellido, 
                          password=generate_password_hash(password1, method='sha256'))
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user, remember=True)
            flash('¡Cuenta creada exitosamente!', category='success')
            return redirect(url_for('views.home'))
            
    return render_template("register.html", user=current_user)