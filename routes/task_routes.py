from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, Task, User
import bleach

task_bp = Blueprint('task_bp', __name__)


@task_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth_bp.login'))

    search_query = request.args.get('search', '')

    if search_query:
        tasks = Task.query.filter(Task.title.like(f'%{search_query}%'), Task.user_id == session['user_id']).all()
    else:
        tasks = Task.query.filter_by(user_id=session['user_id']).all()

    return render_template('dashboard.html', tasks=tasks, search_query=search_query)


@task_bp.route('/task/create', methods=['GET', 'POST'])
def create_task():
    if 'user_id' not in session:
        return redirect(url_for('auth_bp.login'))

    if request.method == 'POST':
        title = bleach.clean(request.form['title'].strip(), tags=[], strip=True)
        description = bleach.clean(request.form['description'].strip(), tags=[], strip=True)

        if not title:
            flash('Title is required!')
            return redirect(url_for('task_bp.create_task'))

        new_task = Task(
            title=title,
            description=description,
            user_id=session['user_id']
        )

        db.session.add(new_task)
        db.session.commit()

        flash('Task created successfully!')
        return redirect(url_for('task_bp.dashboard'))

    return render_template('create_task.html')

@task_bp.route('/task/update/<int:task_id>', methods=['GET', 'POST'])
def update_task(task_id):
    if 'user_id' not in session:
        return redirect(url_for('auth_bp.login'))

    task = Task.query.get_or_404(task_id)

    if task.user_id != session.get('user_id') and not session.get('is_admin'):
        abort(403)

    if request.method == 'POST':
        task.title = request.form['title']
        task.description = request.form['description']
        task.completed = 'completed' in request.form

        db.session.commit()

        flash('Task updated successfully!')
        return redirect(url_for('task_bp.dashboard'))

    return render_template('update_task.html', task=task)