from flask import Blueprint, render_template, request, flash, redirect, url_for, abort
from flask_login import login_required, current_user
from .models import Movie, Comment
from . import db
from datetime import datetime

views = Blueprint('views', __name__)

@views.route('/')
@login_required
def home():
    movies = Movie.query.order_by(Movie.created_at.desc()).all()
    return render_template("home.html", user=current_user, movies=movies)

@views.route('/create-movie', methods=['GET', 'POST'])
@login_required
def create_movie():
    if request.method == 'POST':
        title = request.form.get('title')
        director = request.form.get('director')
        release_date_raw = request.form.get('release_date')
        synopsis = request.form.get('synopsis')
        
        if not all([title, director, release_date, synopsis]):
            flash('Por favor complete todos los campos.', category='error')
        elif len(title) < 3 or len(director) < 3 or len(synopsis) < 3:
            flash('Todos los campos deben tener al menos 3 caracteres.', category='error')
        else:
            try:
                release_date = datetime.strptime(release_date_raw, '%Y-%m-%d')
                existing_movie = Movie.query.filter_by(title=title).first()

                if existing_movie:
                    flash('Ya existe una película con ese título.', category='error')
                else:
                    new_movie = Movie(
                        title=title,
                        director=director,
                        release_date=release_date,
                        synopsis=synopsis,
                        user_id=current_user.id
                    )
                    db.session.add(new_movie)
                    db.session.commit()
                    flash('¡Película creada exitosamente!', category='success')
                    return redirect(url_for('views.home'))
            except ValueError:
                flash('Formato de fecha inválido.', category='error')
            # Si llegamos aquí, hubo un error; re-renderizamos el formulario
            return render_template("create_movie.html", user=current_user,
                                   title=title, director=director,
                                   release_date=release_date_raw, synopsis=synopsis)

    # GET
    return render_template("create_movie.html", user=current_user)

@views.route('/movie/<int:id>')
@login_required
def view_movie(id):
    movie = Movie.query.get_or_404(id)
    comments = Comment.query.filter_by(movie_id=id).order_by(Comment.created_at.desc()).all()
    return render_template("view_movie.html", user=current_user, movie=movie, comments=comments)

@views.route('/edit-movie/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_movie(id):
    movie = Movie.query.get_or_404(id)
    if movie.user_id != current_user.id:
        abort(403)
        
    if request.method == 'POST':
        title = request.form.get('title')
        director = request.form.get('director')
        release_date_raw = request.form.get('release_date')
        synopsis = request.form.get('synopsis')
        
        if not all([title, director, release_date, synopsis]):
            flash('Por favor complete todos los campos.', category='error')
        elif len(title) < 3 or len(director) < 3 or len(synopsis) < 3:
            flash('Todos los campos deben tener al menos 3 caracteres.', category='error')
        else:
            try:
                release_date = datetime.strptime(release_date_raw, '%Y-%m-%d')
                existing_movie = Movie.query.filter(
                    Movie.title == title,
                    Movie.id != id
                ).first()

                if existing_movie:
                    flash('Ya existe una película con ese título.', category='error')
                else:
                    movie.title = title
                    movie.director = director
                    movie.release_date = release_date
                    movie.synopsis = synopsis
                    db.session.commit()
                    flash('¡Película actualizada exitosamente!', category='success')
                    return redirect(url_for('views.view_movie', id=id))
            except ValueError:
                flash('Formato de fecha inválido.', category='error')

            # Re-render con los valores que el usuario intentó enviar para no perderlos
            return render_template("edit_movie.html", user=current_user, movie=movie,
                                   title=title, director=director,
                                   release_date=release_date_raw, synopsis=synopsis)

    # GET
    return render_template("edit_movie.html", user=current_user, movie=movie)

@views.route('/delete-movie/<int:id>')
@login_required
def delete_movie(id):
    movie = Movie.query.get_or_404(id)
    if movie.user_id != current_user.id:
        abort(403)
        
    db.session.delete(movie)
    db.session.commit()
    flash('Película eliminada.', category='success')
    return redirect(url_for('views.home'))

@views.route('/add-comment/<int:movie_id>', methods=['POST'])
@login_required
def add_comment(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    if movie.user_id == current_user.id:
        flash('No puedes comentar tu propia película.', category='error')
        return redirect(url_for('views.view_movie', id=movie_id))
        
    content = request.form.get('content')
    if not content:
        flash('El comentario no puede estar vacío.', category='error')
    else:
        comment = Comment(
            content=content,
            user_id=current_user.id,
            movie_id=movie_id
        )
        db.session.add(comment)
        db.session.commit()
        flash('¡Comentario agregado!', category='success')
    
    return redirect(url_for('views.view_movie', id=movie_id))

@views.route('/delete-comment/<int:comment_id>')
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    if comment.user_id != current_user.id:
        abort(403)
        
    movie_id = comment.movie_id
    db.session.delete(comment)
    db.session.commit()
    flash('Comentario eliminado.', category='success')
    return redirect(url_for('views.view_movie', id=movie_id))